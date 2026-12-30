"""Palabras en micro:bit V2 (experimental): proyecto de MakeCode (.mkcd) que escucha las palabras del modelo.

La red va en C++ dentro del proyecto. El servidor no compila nada: lo hace el editor de MakeCode (ADR 0009, 0022 y 0023).
"""

from __future__ import annotations

import base64
import json
import re
from xml.sax.saxutils import escape

import numpy as np

from entrenamodelosml import microbit
from entrenamodelosml.exportadores.api import Base

FUENTES = ("palabras.h", "palabrastablas.h", "palabrasred.h", "palabras.cpp", "palabrasplaca.cpp", "palabras.ts")
PESOS = ("peso0", "sesgo0", "pesod", "sesgod", "pesop", "sesgop", "pesof", "sesgof")


def _tabla(t: dict) -> np.ndarray:
    return np.frombuffer(base64.b64decode(t["b64"]), "<f4").reshape(t["forma"])


def _numero(x: float) -> str:
    s = f"{x:.5g}"
    return (s if "." in s or "e" in s else s + ".") + "f"


def red_en_cpp(rasgos: dict, cabeza: dict) -> str:
    """palabrasred.h: los pesos del modelo como tablas de C++."""
    constantes = {"T": rasgos["tramas"], "C": cabeza["canales"], "K": len(cabeza["palabras"]),
                  "SUELO": _numero(rasgos["suelo"]), "SEGUIDAS": cabeza["seguidas"]}
    s = ["#pragma once", "// La red entrenada en EntrenaModelosML: no la cambies a mano."]
    s += [f"#define PAL_{k} {v}" for k, v in constantes.items()]
    for nombre in PESOS:
        v = [_numero(x) for x in _tabla(cabeza[nombre]).ravel().tolist()]
        s.append(f"static const float {nombre.upper()}[{len(v)}] = {{")
        s += [",".join(v[i:i + 12]) + "," for i in range(0, len(v), 12)]
        s.append("};")
    return "\n".join(s) + "\n"


def identificadores(etiquetas: list[str]) -> list[str]:
    """Un nombre de TypeScript distinto por palabra: «luz verde» → LuzVerde."""
    salida: list[str] = []
    for i, e in enumerate(etiquetas, start=1):
        s = "".join(p[0].upper() + p[1:] for p in re.findall(r"[A-Za-z0-9]+", e))
        if not s or s[0].isdigit():
            s = f"Palabra{s or i}"
        while s.lower() in {x.lower() for x in salida}:
            s += f"_{i}"
        salida.append(s)
    return salida


def _bloque(texto: str) -> str:
    """Texto que se puede poner entre comillas en un comentario //% block="..." de MakeCode."""
    return " ".join(re.sub(r"[\\|%$*`\[\]{}]", " ", texto.replace('"', "'")).split())


class Exportador(Base):
    def exportar(self, e):
        cabeza = e.modelo["cabeza"]
        palabras = [e.modelo["clases"][c] for c in cabeza["palabras"]]
        etiquetas = microbit.etiquetas(palabras)
        ids = identificadores(etiquetas)
        seguridad = cabeza["seguridad"]
        valores = {
            "enum": e.t("enum"), "categoria": _bloque(e.t("categoria")), "seguridad": str(seguridad), "cuantas": str(len(ids)),
            "miembros": ",\n".join(f'    //% block="{_bloque(texto) or etiqueta}"\n    {i}'
                                   for i, texto, etiqueta in zip(ids, palabras, etiquetas)),
            "bloque.oir": e.t("bloque.oir", palabra="$palabra"),
            "bloque.minima": e.t("bloque.minima", n="$porcentaje"),
            "bloque.seguridad": e.t("bloque.seguridad", palabra="$palabra"),
            **{f"ayuda.{b}": e.t(f"ayuda.{b}") for b in ("oir", "minima", "seguridad")},
        }

        def recurso(nombre: str) -> str:
            if nombre == "palabrasred.h":
                return red_en_cpp(e.modelo["rasgos"], cabeza)
            return re.sub(r"\{\{([\w.]+)\}\}", lambda m: valores[m.group(1)], self.recurso(nombre).read_text(encoding="utf-8"))

        nombre = " ".join(e.nombre.split()) or "micro:bit"
        # main.ts va el último: MakeCode ejecuta los archivos por orden.
        fuentes = {"main.blocks": self.programa_bloques(ids, seguridad), "README.md": self.leeme(e, nombre, palabras),
                   **{x: recurso(x) for x in FUENTES}, "main.ts": self.programa(ids, seguridad)}
        config = {"name": nombre, "description": "", "dependencies": {"core": "*", "radio": "*", "microphone": "*"},
                  "files": list(fuentes), "targetVersions": {"target": microbit.VERSION_MAKECODE},
                  "disablesVariants": ["mbdal"],        # la V1 no tiene micrófono ni memoria para esto
                  "preferredEditor": "blocksprj"}
        proyecto = {**fuentes, "pxt.json": json.dumps(config, indent=4, ensure_ascii=False) + "\n"}
        ruta = e.salida / f"microbit-{e.nombre_archivo}.mkcd"
        ruta.write_bytes(microbit.empaquetar(proyecto, nombre))
        return ruta

    # El programa de partida: la pantalla muestra un momento el número de la palabra.

    def programa(self, ids: list[str], seguridad: int) -> str:
        s = [f"palabrasML.seguridadMinima({seguridad})"]
        s += [f"palabrasML.alOir(PalabraML.{p}, function () {{\n    basic.showNumber({i})\n    basic.pause(500)\n"
              "    basic.clearScreen()\n})" for i, p in enumerate(ids, start=1)]
        return "\n".join(s) + "\n"

    def programa_bloques(self, ids: list[str], seguridad: int) -> str:
        """El mismo programa, en el formato de los bloques."""
        numero = '<value name="{}"><shadow type="{}"><field name="{}">{}</field></shadow></value>'
        s = ['<xml xmlns="http://www.w3.org/1999/xhtml"><block type="pxt-on-start" x="0" y="0"><statement name="HANDLER">'
             '<block type="emml_palabras_minima">'
             + numero.format("porcentaje", "math_number_minmax", "SLIDER", seguridad) + "</block></statement></block>"]
        for i, p in enumerate(ids):
            s.append(f'<block type="emml_palabras_al_oir" x="{i * 330}" y="160"><field name="palabra">PalabraML.{escape(p)}</field>'
                     '<statement name="HANDLER"><block type="device_show_number">'
                     + numero.format("number", "math_number", "NUM", i + 1)
                     + '<next><block type="device_pause">' + numero.format("pause", "timePicker", "ms", 500)
                     + '<next><block type="device_clear_display"></block></next></block></next></block></statement></block>')
        return "".join(s) + "</xml>\n"

    def leeme(self, e, nombre: str, palabras: list[str]) -> str:
        lista = "\n".join(f"- **{i}**: {c}" for i, c in enumerate(palabras, start=1))
        avisos = "\n".join(f"- {e.t(f'leeme.{x}')}" for x in ("voces", "fallos", "sonido"))
        return "\n\n".join([f"# {nombre}", e.t("leeme.intro"), lista, avisos, e.t("leeme.datos"), e.resumen()]) + "\n"
