"""micro:bit V2 (2.1, experimental): programas de MakeCode para medir con los sensores de la placa.

Una «receta» es la lista de sensores elegidos. Decide qué columnas tiene cada fila y qué código
de la placa las calcula. Cada fila resume un segundo de lecturas en números enteros. El modelo que
se descargue después debe usar la misma receta: así la placa mide igual al aprender y al reconocer.

Los programas se entregan como proyecto de MakeCode (.mkcd). El servidor no compila nada: lo hace
el editor de MakeCode al pulsar «Descargar» (ADR 0009 y 0019).
"""

from __future__ import annotations

import json
import lzma
import re
import unicodedata
from dataclasses import dataclass
from pathlib import Path

from ..textos import buscar, leer_textos

RECURSOS = Path(__file__).parent / "recursos"

PAPELES = ("registro", "emisora", "receptora")
MAX_COLUMNAS = 27          # 3 mensajes de radio de 9 enteros de 16 bits (19 bytes por mensaje)
FILAS_POR_GRABACION = 10

# Versión que se declara en los proyectos. MakeCode avisa de «proyecto demasiado nuevo» si su versión
# mayor es menor que esta, y aplica conversiones antiguas si no se declara ninguna.
VERSION_MAKECODE = "8.0.0"


@dataclass(frozen=True)
class Sensor:
    id: str
    columnas: tuple[str, ...]
    solo_radio: bool = False    # con una sola placa los botones sirven para grabar


SENSORES = (
    Sensor("acelerometro", ("media_x", "var_x", "min_x", "max_x", "media_y", "var_y", "min_y", "max_y",
                            "media_z", "var_z", "min_z", "max_z", "fuerza_media", "fuerza_var")),
    Sensor("microfono", ("sonido_media", "sonido_max", "golpes")),
    Sensor("luz", ("luz",)),
    Sensor("temperatura", ("temperatura",)),
    Sensor("brujula", ("campo_x", "campo_y", "campo_z")),
    Sensor("botones", ("boton_a", "boton_b"), solo_radio=True),
    Sensor("logo", ("logo",)),
)
POR_ID = {s.id: s for s in SENSORES}


def rango(columna: str) -> tuple[int, int]:
    """Valores que puede dar la placa en una columna. Fuera de ahí, la fila no viene de una micro:bit."""
    if columna.startswith("fuerza"):
        return 0, 3600
    if columna.startswith("var_"):
        return 0, 2100
    if columna.startswith(("media_", "min_", "max_")):
        return -2100, 2100      # milésimas de g; el acelerómetro de MakeCode llega a ±2 g
    if columna.startswith("campo_"):
        return -5000, 5000
    return {"golpes": (0, 25), "temperatura": (-40, 105), "boton_a": (0, 1), "boton_b": (0, 1),
            "logo": (0, 1)}.get(columna, (0, 255))


class ErrorReceta(ValueError):
    """La combinación de sensores no es válida. `motivo` es la clave del error (sin «error.»)."""

    def __init__(self, motivo: str):
        super().__init__(motivo)
        self.motivo = motivo


def ordenar(ids) -> list[str]:
    """Sensores sin repetir y siempre en el mismo orden, para que las columnas no dependan de cómo se pidan."""
    pedidos = set(ids)
    if not pedidos or pedidos - set(POR_ID):
        raise ErrorReceta("microbit_sensores")
    return [s.id for s in SENSORES if s.id in pedidos]


def columnas(ids) -> list[str]:
    return [c for i in ordenar(ids) for c in POR_ID[i].columnas]


def sensores_de(nombres) -> list[str] | None:
    """Los sensores cuyas columnas son exactamente `nombres`, o None si no salen de una micro:bit."""
    if not nombres:
        return None
    ids = [s.id for s in SENSORES if s.columnas[0] in nombres]
    return ids if ids and columnas(ids) == list(nombres) else None


def grupo_radio(proyecto_id: int) -> int:
    """Grupo de radio propuesto: distinto en cada proyecto, para que no se mezclen las parejas de un aula."""
    return proyecto_id % 255 + 1


def traductor(idioma: str):
    """Función que da los textos de `locales/` en ese idioma (o en castellano, si falta)."""
    textos = leer_textos(Path(__file__).parent)
    return lambda clave: buscar(textos, clave, idioma) or clave


# --- Nombres de las clases ---------------------------------------------------------------

def etiqueta(nombre: str) -> str:
    """Nombre de clase que se puede escribir en la pantalla de la placa y en un CSV: ASCII, sin separadores."""
    ascii_ = "".join(c for c in unicodedata.normalize("NFD", nombre.replace("ß", "ss")) if ord(c) < 128)
    return " ".join(re.sub(r"[^A-Za-z0-9 _.+-]", " ", ascii_).split())


def etiquetas(nombres: list[str]) -> list[str]:
    """Una etiqueta distinta por clase, en el mismo orden. Si dos coinciden o quedan vacías, llevan número."""
    salida: list[str] = []
    for i, nombre in enumerate(nombres, start=1):
        e = etiqueta(nombre)
        if not e or e.lower() in {x.lower() for x in salida}:
            e = f"{e} {i}".strip()
            while e.lower() in {x.lower() for x in salida}:
                e += "_"
        salida.append(e)
    return salida


# --- Código ------------------------------------------------------------------------------

def _recurso(nombre: str) -> str:
    return (RECURSOS / nombre).read_text(encoding="utf-8")


def codigo_medida(ids, kit: bool = False) -> str:
    """El archivo que mide un segundo. Los trozos «//#sensor» solo quedan si se ha elegido ese sensor.
    Con `kit`, mide también los módulos del kit escolar (`kits/microbit.py`) y puede no usar los de la placa."""
    elegidos = {"kit", *(ordenar(ids) if ids else ())} if kit else set(ordenar(ids))
    lineas, dentro = [], None
    for linea in _recurso("medida.ts").splitlines():
        marca = re.match(r"\s*//#(\w+)$", linea)
        if marca:
            dentro = None if marca.group(1) == "fin" else marca.group(1)
            continue
        if dentro is None or dentro in elegidos:
            lineas.append(linea)
    return "\n".join(lineas) + "\n"


def _rellenar(texto: str, valores: dict[str, str]) -> str:
    return re.sub(r"\{\{([\w.]+)\}\}", lambda m: valores[m.group(1)], texto)


def _una_linea(texto: str) -> str:
    return " ".join(texto.replace('"', "'").split())


def proyecto(papel: str, ids, clases: list[str], radio: int, nombre: str, t) -> dict:
    """Archivos del proyecto de MakeCode. `t(clave)` da los textos en el idioma elegido."""
    if papel not in PAPELES:
        raise ValueError(papel)
    ids = ordenar(ids)
    if papel == "registro" and any(POR_ID[i].solo_radio for i in ids):
        raise ErrorReceta("microbit_botones")
    if papel != "emisora" and not clases:
        raise ErrorReceta("microbit_sin_clases")
    valores = {
        "bloque": _una_linea(t(f"microbit.bloque_{papel}")).replace("$", ""),
        "categoria": _una_linea(t("microbit.categoria")),
        "columnas": json.dumps(["clase", *columnas(ids)]),
        "n_columnas": str(len(columnas(ids))),
        "clases": json.dumps(etiquetas(clases)),
        "filas": str(FILAS_POR_GRABACION),
        "radio": str(int(radio)),
    }
    dependencias = {"core": "*"}
    archivos = {}
    if papel != "receptora":
        archivos["medida.ts"] = codigo_medida(ids)
        dependencias["microphone"] = "*"
    if papel != "emisora":
        archivos["registro.ts"] = _rellenar(_recurso("comun.ts"), valores)
        dependencias["datalogger"] = "*"
    if papel != "registro":
        dependencias["radio"] = "*"
    archivos["programa.ts"] = _rellenar(_recurso(f"{papel}.ts"), valores)
    leeme = "\n\n".join([f"# {nombre}", t(f"microbit.leeme_{papel}"),
                         t("microbit.leeme_columnas") + " " + ", ".join(columnas(ids))])
    # main.ts va el último: MakeCode ejecuta los archivos por orden.
    fuentes = {"main.blocks": _recurso("main.blocks"), "README.md": leeme + "\n", **archivos,
               "main.ts": "programaML.empezar()\n"}
    config = {"name": nombre, "description": "", "dependencies": dependencias, "files": list(fuentes),
              "targetVersions": {"target": VERSION_MAKECODE}, "preferredEditor": "blocksprj"}
    return {**fuentes, "pxt.json": json.dumps(config, indent=4, ensure_ascii=False) + "\n"}


def empaquetar(archivos: dict, nombre: str) -> bytes:
    """Proyecto de MakeCode (.mkcd): un JSON comprimido con LZMA. Sin `cloudId`, la web no lo importa."""
    contenido = {
        "meta": {"cloudId": "pxt/microbit", "targetVersions": {"target": VERSION_MAKECODE},
                 "editor": "blocksprj", "name": nombre},
        "source": json.dumps(archivos, ensure_ascii=False),
    }
    return lzma.compress(json.dumps(contenido).encode("utf-8"), format=lzma.FORMAT_ALONE)
