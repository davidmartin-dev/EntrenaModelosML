"""micro:bit V2 (experimental): proyecto de MakeCode (.mkcd) con el modelo y bloques propios para usarlo.

El programa mide con el mismo código con el que se registraron las filas (`microbit.codigo_medida`) y
decide con los mismos votos enteros que la plataforma. No compila nada: lo hace el editor de MakeCode.
"""

from __future__ import annotations

import base64
import json
import re
from xml.sax.saxutils import escape

import numpy as np

from entrenamodelosml import microbit
from entrenamodelosml.exportadores.api import Base, ErrorExportacion
from entrenamodelosml.microbit import modelo as placa

SEGURIDAD = 60          # % de votos por debajo del cual la placa responde «no lo sé»
# Palabra en castellano ya entrenada (ADR 0022). Su C++ lo compila el editor de MakeCode.
PALABRA = ("palabra.h", "palabradatos.h", "palabra.cpp", "palabraplaca.cpp", "palabra.ts")
SEGURIDAD_PALABRA = 70
BLOQUES = ("empezar", "terminar", "detecta", "nombre", "votos", "seguridad", "medidas", "usb")


def _tabla(t: dict) -> np.ndarray:
    return np.frombuffer(base64.b64decode(t["b64"]), {"f32": "<f4", "i32": "<i4"}[t["tipo"]]).reshape(t["forma"])


def arboles(cabeza: dict, n_clases: int) -> list[placa.ArbolEntero] | None:
    """Los árboles enteros del modelo portable, o None si lleva decimales (es de otro algoritmo)."""
    salida = []
    for a in cabeza["arboles"]:
        umbral, votos = _tabla(a["umbral"]), _tabla(a["valor"]) * placa.VOTOS
        enteros = np.zeros((len(votos), n_clases), int)
        enteros[:, cabeza["clases_vistas"]] = np.round(votos)
        if (umbral != np.round(umbral)).any() or np.abs(votos - np.round(votos)).max() > 1e-3 \
                or (enteros.sum(1) != placa.VOTOS).any():
            return None
        salida.append(placa.ArbolEntero(_tabla(a["izq"]).tolist(), _tabla(a["der"]).tolist(),
                                        _tabla(a["rasgo"]).tolist(), umbral.astype(int).tolist(), enteros.tolist()))
    return salida


def identificadores(etiquetas: list[str]) -> list[str]:
    """Un nombre de TypeScript distinto por clase: «boca abajo» → BocaAbajo."""
    salida: list[str] = []
    for i, e in enumerate(etiquetas, start=1):
        s = "".join(p[0].upper() + p[1:] for p in re.findall(r"[A-Za-z0-9]+", e))
        if not s or s[0].isdigit():
            s = f"Clase{s or i}"
        while s.lower() in {x.lower() for x in salida} | {"nolose"}:
            s += f"_{i}"
        salida.append(s)
    return salida


def _bloque(texto: str) -> str:
    """Texto que se puede poner entre comillas en un comentario //% block="..." de MakeCode."""
    return " ".join(re.sub(r"[\\|%$*`\[\]{}]", " ", texto.replace('"', "'")).split())


class Exportador(Base):
    def exportar(self, e):
        columnas = list(e.modelo["rasgos"].get("columnas") or [])
        sensores = microbit.sensores_de(columnas)
        if sensores is None:
            raise ErrorExportacion(e.t("error.columnas"))
        clases = e.modelo["clases"]
        bosque = arboles(e.modelo["cabeza"], len(clases))
        # Sin normalizar: las lecturas llegan al modelo tal como salen del sensor.
        if bosque is None or _tabla(e.modelo["rasgos"]["media"]).any() or (_tabla(e.modelo["rasgos"]["escala"]) != 1).any():
            raise ErrorExportacion(e.t("error.algoritmo"))
        etiquetas = microbit.etiquetas(clases)
        ids = identificadores(etiquetas)
        valores = {
            "enum": e.t("enum"), "categoria": _bloque(e.t("categoria")), "seguridad": str(SEGURIDAD),
            "cabecera": json.dumps(",".join([e.t("usb.clase"), e.t("usb.seguridad"), *columnas])),
            "miembros": ",\n".join(f'    //% block="{_bloque(texto) or etiqueta}"\n    {i}' for i, texto, etiqueta in
                                   zip([*ids, "NoLoSe"], [*clases, e.t("no_lo_se")], [*etiquetas, "?"])),
        }
        for b in BLOQUES:
            valores[f"ayuda.{b}"] = e.t(f"ayuda.{b}")
        valores.update({
            "bloque.empezar": e.t("bloque.empezar", clase="$clase"),
            "bloque.terminar": e.t("bloque.terminar", clase="$clase"),
            "bloque.detecta": e.t("bloque.detecta", clase="$clase"),
            "bloque.nombre": e.t("bloque.nombre"),
            "bloque.votos": e.t("bloque.votos", clase="$clase"),
            "bloque.seguridad": e.t("bloque.seguridad", n="$porcentaje"),
            "bloque.medidas": e.t("bloque.medidas", n="$medidas"),
            "bloque.usb": e.t("bloque.usb"),
            "bloque.palabra": e.t("bloque.palabra", n="$seguridad"),
            "ayuda.palabra": e.t("ayuda.palabra"),
            "palabra.categoria": _bloque(e.t("palabra.categoria")), "palabra.seguridad": str(SEGURIDAD_PALABRA),
        })

        def recurso(ruta: str) -> str:
            return re.sub(r"\{\{([\w.]+)\}\}", lambda m: valores[m.group(1)], self.recurso(ruta).read_text(encoding="utf-8"))

        palabra = e.opciones.get("palabra") == "musica"
        nombre = " ".join(e.nombre.split()) or "micro:bit"
        # main.ts va el último: MakeCode ejecuta los archivos por orden.
        fuentes = {
            "main.blocks": self.programa_bloques(ids, palabra),
            "README.md": self.leeme(e, nombre, clases, sensores, bosque, palabra),
            "medida.ts": microbit.codigo_medida(sensores),
            "modelo.ts": placa.codigo(bosque, etiquetas, columnas),
            "bloques.ts": recurso("bloques.ts"),
            **({x: recurso(f"palabra/{x}") for x in PALABRA} if palabra else {}),
            "main.ts": self.programa(ids, palabra),
        }
        config = {"name": nombre, "description": "", "dependencies": {"core": "*", "radio": "*", "microphone": "*"},
                  "files": list(fuentes), "targetVersions": {"target": microbit.VERSION_MAKECODE},
                  "preferredEditor": "blocksprj"}
        if palabra:
            config["disablesVariants"] = ["mbdal"]   # la V1 no tiene micrófono ni memoria para esto
        proyecto = {**fuentes, "pxt.json": json.dumps(config, indent=4, ensure_ascii=False) + "\n"}
        ruta = e.salida / f"microbit-{e.nombre_archivo}.mkcd"
        ruta.write_bytes(microbit.empaquetar(proyecto, nombre))
        return ruta

    # El programa de partida: la pantalla muestra el número de la clase, el mismo que al registrar las filas.

    def programa(self, ids: list[str], palabra: bool) -> str:
        s = [f"miModelo.seguridadMinima({SEGURIDAD})"]
        s += [f"miModelo.alEmpezar(ClaseML.{c}, function () {{\n    basic.showNumber({i})\n}})"
              for i, c in enumerate(ids, start=1)]
        s.append('miModelo.alEmpezar(ClaseML.NoLoSe, function () {\n    basic.showString("?")\n})')
        if palabra:
            s.append(f"palabraML.alOir({SEGURIDAD_PALABRA}, function () {{\n    basic.showIcon(IconNames.EighthNote)\n}})")
        return "\n".join(s) + "\n"

    def programa_bloques(self, ids: list[str], palabra: bool) -> str:
        """El mismo programa, en el formato de los bloques."""
        numero = '<value name="{}"><shadow type="{}"><field name="{}">{}</field></shadow></value>'
        s = ['<xml xmlns="http://www.w3.org/1999/xhtml"><block type="pxt-on-start" x="0" y="0"><statement name="HANDLER">'
             '<block type="emml_seguridad">'
             + numero.format("porcentaje", "math_number_minmax", "SLIDER", SEGURIDAD) + "</block></statement></block>"]
        for i, c in enumerate([*ids, "NoLoSe"]):
            hacer = '<block type="device_show_number">' + numero.format("number", "math_number", "NUM", i + 1) + "</block>" \
                if i < len(ids) else '<block type="device_print_message">' + numero.format("text", "text", "TEXT", "?") + "</block>"
            s.append(f'<block type="emml_al_empezar" x="{(i % 3) * 330}" y="{160 + i // 3 * 160}"><field name="clase">ClaseML.{escape(c)}'
                     f'</field><statement name="HANDLER">{hacer}</statement></block>')
        if palabra:
            s.append('<block type="emml_al_oir" x="330" y="0">'
                     + numero.format("seguridad", "math_number_minmax", "SLIDER", SEGURIDAD_PALABRA)
                     + '<statement name="HANDLER"><block type="basic_show_icon"><field name="i">IconNames.EighthNote</field>'
                     '</block></statement></block>')
        return "".join(s) + "</xml>\n"

    def leeme(self, e, nombre, clases, sensores, bosque, palabra: bool) -> str:
        lista = "\n".join(f"- **{i}**: {c}" for i, c in enumerate(clases, start=1))
        avisos = [e.t("leeme.igual")]
        avisos += [e.t(f"leeme.{s}") for s in ("microfono", "brujula", "luz", "botones") if s in sensores]
        avisos += [e.t("leeme.palabra")] if palabra else []
        ocupa = e.t("leeme.tamano", arboles=len(bosque), preguntas=sum(a.preguntas for a in bosque),
                    kb=max(1, round(placa.bytes_estimados(bosque) / 1000)))
        return "\n\n".join([f"# {nombre}", e.t("leeme.intro"), f"{lista}\n- **?**: {e.t('no_lo_se')}",
                            "\n".join(f"- {a}" for a in avisos), ocupa, e.resumen()]) + "\n"
