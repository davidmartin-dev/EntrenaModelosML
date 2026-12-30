"""Kit de micro:bit V2 (experimental): proyecto de MakeCode que mide con los módulos del kit, decide y mueve sus salidas.

Parte del exportador `microbit_makecode`. El programa mide con el mismo código con el que se registraron las filas
(`medida.ts` y `kit.ts`), decide con los mismos votos enteros que la plataforma y habla con `lector.html`.
No compila nada: lo hace el editor de MakeCode.
"""

from __future__ import annotations

import base64
import json
import re
import zipfile

import numpy as np

from entrenamodelosml import kits, microbit
from entrenamodelosml.exportadores.api import Base, ErrorExportacion
from entrenamodelosml.kits import microbit as kit
from entrenamodelosml.microbit import modelo as placa

SEGURIDAD = 60          # % de votos por debajo del cual la placa responde «no lo sé»
LUCES = ("Rojo", "Amarillo", "Verde")
# Los huecos de los bloques: en los textos, {clase}; en MakeCode, $clase.
BLOQUES = {"empezar": {"clase": "$clase"}, "terminar": {"clase": "$clase"}, "detecta": {"clase": "$clase"}, "nombre": {},
           "votos": {"clase": "$clase"}, "seguridad": {"n": "$porcentaje"}, "medidas": {"n": "$medidas"}, "medida": {"medida": "$medida"},
           "servo": {"servo": "$servo", "n": "$grados"}, "semaforo": {"luz": "$luz"}, "tira": {"n": "$ledes", "color": "$color"},
           "pitar": {"n": "$veces"}, "probar": {}}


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


def _trozos(texto: str, quedan) -> str:
    """Quita los trozos «//#nombre ... //#fin» de las salidas que no caben en los pines."""
    lineas, dentro = [], None
    for linea in texto.splitlines():
        marca = re.match(r"\s*//#(\w+)$", linea)
        if marca:
            dentro = None if marca.group(1) == "fin" else marca.group(1)
        elif dentro is None or dentro in quedan:
            lineas.append(linea)
    return "\n".join(lineas) + "\n"


class Exportador(Base):
    def exportar(self, e):
        columnas = list(e.modelo["rasgos"].get("columnas") or [])
        sensores = kit.receta_de(columnas)
        if sensores is None:
            raise ErrorExportacion(e.t("error.columnas"))
        clases = e.modelo["clases"]
        bosque = arboles(e.modelo["cabeza"], len(clases))
        # Sin normalizar: las lecturas llegan al modelo tal como salen del sensor.
        if bosque is None or _tabla(e.modelo["rasgos"]["media"]).any() or (_tabla(e.modelo["rasgos"]["escala"]) != 1).any():
            raise ErrorExportacion(e.t("error.algoritmo"))
        propios, modulos = kit.leer_receta(",".join(sensores))
        salidas = kit.salidas(modulos)
        etiquetas = microbit.etiquetas(clases)
        ids = identificadores(etiquetas)
        base = kits.traductor(e.idioma)

        def miembros(nombres, textos):
            return ",\n".join(f'    //% block="{t}"\n    {n}' for n, t in zip(nombres, textos))
        valores = {
            "categoria": _bloque(e.t("categoria")), "categoria_salidas": _bloque(e.t("categoria_salidas")), "seguridad": str(SEGURIDAD),
            "cabecera": json.dumps(",".join(["clase", *columnas])),
            "miembros": miembros([*ids, "NoLoSe"], [_bloque(c) or x for c, x in zip([*clases, e.t("no_lo_se")], [*etiquetas, "?"])]),
            "medidas": miembros(identificadores(columnas), columnas),
            "sonido": f"pins.setAudioPin(DigitalPin.{salidas['zumbador'][0]})" if "zumbador" in salidas else "pins.setAudioPinEnabled(false)",
            "tira": salidas.get("tira", ("",))[0],
            **{f"semaforo.{i}": p for i, p in enumerate(salidas.get("semaforo", ()))},
            **{c: e.t(c) for c in ("salidas_ts", "enum", "enum_medida", "enum_luz", "enum_color", "enum_servo")},
            **{c: _bloque(e.t(c)) for c in [*(f"luz.{x}" for x in ("rojo", "amarillo", "verde", "ninguna")),
                                            *(f"color.{x}" for x in ("rojo", "naranja", "amarillo", "verde", "azul", "violeta", "blanco"))]},
            **{f"ayuda.{b}": e.t(f"ayuda.{b}") for b in BLOQUES},
            **{f"bloque.{b}": e.t(f"bloque.{b}", **huecos) for b, huecos in BLOQUES.items()},
        }

        def recurso(nombre: str) -> str:
            return kits.rellenar(_trozos(self.recurso(nombre).read_text(encoding="utf-8"), salidas), valores)

        nombre = " ".join(e.nombre.split()) or "micro:bit"
        # main.ts va el último: MakeCode ejecuta los archivos por orden.
        fuentes = {
            "main.blocks": self.programa_bloques(ids, "semaforo" in salidas),
            "README.md": self.leeme(e, nombre, clases, modulos, salidas, bosque, base),
            "kit.ts": kit.codigo_kit(modulos), "medida.ts": microbit.codigo_medida(propios, kit=True),
            "modelo.ts": placa.codigo(bosque, etiquetas, columnas),
            "salidas.ts": recurso("salidas.ts"), "bloques.ts": recurso("bloques.ts"),
            "main.ts": self.programa(ids, "semaforo" in salidas),
        }
        config = {"name": nombre, "description": "", "dependencies": {"core": "*", "radio": "*", "microphone": "*"},
                  "files": list(fuentes), "targetVersions": {"target": microbit.VERSION_MAKECODE}, "preferredEditor": "blocksprj"}
        proyecto = {**fuentes, "pxt.json": json.dumps(config, indent=4, ensure_ascii=False) + "\n"}
        titulo = e.t("titulo", proyecto=nombre)
        guia = kit.guia(propios, modulos, clases, e.idioma, base, titulo,
                        [e.t("paso_montar"), base("kits.mb_paso_subir"),
                         *(e.t(f"paso_{p}") for p in ("salidas", "usar", "cambiar", "comprobar"))])
        ruta = e.salida / f"microbit-kit-{e.nombre_archivo}.zip"
        with zipfile.ZipFile(ruta, "w", zipfile.ZIP_DEFLATED) as z:
            z.writestr(f"kit_{e.nombre_archivo}.mkcd", microbit.empaquetar(proyecto, nombre))
            z.writestr("lector.html", kits.lector(e.idioma, base, modelo=True, placa="mb"))
            z.writestr("conexiones.html", guia.replace("</main>", f"<section>{e.resumen_html()}</section>\n</main>"))
        return ruta

    # El programa de partida: la pantalla muestra el número de la clase, el mismo que al registrar las filas, y las tres
    # primeras clases encienden una luz del semáforo. El botón A prueba las salidas.

    def programa(self, ids: list[str], semaforo: bool) -> str:
        s = [f"miModelo.seguridadMinima({SEGURIDAD})"]
        for i, c in enumerate([*ids, "NoLoSe"]):
            hacer = [f"basic.showNumber({i + 1})" if i < len(ids) else 'basic.showString("?")']
            hacer += [f"salidasML.semaforo(LuzML.{self.luz(i, ids)})"] if semaforo else []
            s.append(f"miModelo.alEmpezar(ClaseML.{c}, function () {{\n" + "\n".join(f"    {x}" for x in hacer) + "\n})")
        s.append("input.onButtonPressed(Button.A, function () {\n    salidasML.probar()\n})")
        return "\n".join(s) + "\n"

    @staticmethod
    def luz(i: int, ids: list[str]) -> str:
        return LUCES[i] if i < min(len(ids), len(LUCES)) else "Ninguna"

    def programa_bloques(self, ids: list[str], semaforo: bool) -> str:
        """El mismo programa, en el formato de los bloques."""
        numero = '<value name="{}"><shadow type="{}"><field name="{}">{}</field></shadow></value>'
        s = ['<xml xmlns="http://www.w3.org/1999/xhtml"><block type="pxt-on-start" x="0" y="0"><statement name="HANDLER">'
             '<block type="emml_seguridad">' + numero.format("porcentaje", "math_number_minmax", "SLIDER", SEGURIDAD)
             + '</block></statement></block><block type="device_button_event" x="420" y="0"><field name="NAME">Button.A</field>'
             '<statement name="HANDLER"><block type="emml_probar"></block></statement></block>']
        for i, c in enumerate([*ids, "NoLoSe"]):
            luz = f'<next><block type="emml_semaforo"><field name="luz">LuzML.{self.luz(i, ids)}</field></block></next>' if semaforo else ""
            hacer = '<block type="device_show_number">' + numero.format("number", "math_number", "NUM", i + 1) if i < len(ids) else \
                '<block type="device_print_message">' + numero.format("text", "text", "TEXT", "?")
            s.append(f'<block type="emml_al_empezar" x="{(i % 3) * 420}" y="{180 + i // 3 * 200}"><field name="clase">ClaseML.{c}'
                     f'</field><statement name="HANDLER">{hacer}{luz}</block></statement></block>')
        return "".join(s) + "</xml>\n"

    def leeme(self, e, nombre, clases, modulos, salidas, bosque, base) -> str:
        lista = "\n".join(f"- **{i}**: {c}" for i, c in enumerate(clases, start=1))
        cables = [f"- {pin}: {base(f'kits.modulo.{m}')}, {cable}" for pin, m, cable in kit.conexiones(modulos)]
        cables += [f"- {pin}: {base(f'kits.modulo.{x}')}, {cable}" for x, suyos in salidas.items()
                   for pin, cable in zip(suyos, kit.CABLES_SALIDAS[x])]
        ocupa = e.t("leeme.tamano", arboles=len(bosque), preguntas=sum(a.preguntas for a in bosque),
                    kb=max(1, round(placa.bytes_estimados(bosque) / 1000)))
        return "\n\n".join([f"# {nombre}", e.t("leeme.intro"), f"{lista}\n- **?**: {e.t('no_lo_se')}",
                            "\n".join([*cables, f"- S8: {base('kits.modulo.servo')}, S"]), ocupa, e.resumen()]) + "\n"
