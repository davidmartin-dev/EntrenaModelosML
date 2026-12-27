"""Dibujos guardados en la carpeta del modelo (`graficos/`).

Un modelo entrenado no cambia, así que un dibujo vale mientras no cambien sus opciones, el idioma, la
versión del dibujante o las filas que lleva pintadas: todo eso forma parte del nombre del archivo. Se borran
con el modelo y no van en las copias de seguridad.
"""

from __future__ import annotations

import hashlib
import json
import os
import threading
from collections.abc import Callable
from pathlib import Path

from . import VERSION

CARPETA = "graficos"
MAX_ARCHIVOS = 40


def clave(tipo: str, opciones: dict) -> str:
    firma = json.dumps([VERSION, opciones], sort_keys=True, ensure_ascii=False, default=str)
    return f"{tipo}-{hashlib.sha256(firma.encode()).hexdigest()[:24]}"


def obtener(carpeta_modelo: Path, tipo: str, opciones: dict, dibujar: Callable[[], str]) -> tuple[str, str, bool]:
    """Devuelve el SVG, su clave y si estaba guardado. Si no se puede escribir, se dibuja igualmente."""
    nombre = clave(tipo, opciones)
    carpeta = Path(carpeta_modelo) / CARPETA
    archivo = carpeta / f"{nombre}.svg"
    try:
        contenido = archivo.read_text(encoding="utf-8")
        os.utime(archivo)   # los que más se miran son los últimos en borrarse
        return contenido, nombre, True
    except OSError:
        pass
    contenido = dibujar()
    try:
        if not Path(carpeta_modelo).is_dir():   # el modelo se ha borrado mientras tanto
            return contenido, nombre, False
        carpeta.mkdir(exist_ok=True)
        temporal = carpeta / f".{nombre}.{os.getpid()}-{threading.get_ident()}.tmp"
        temporal.write_text(contenido, encoding="utf-8")
        temporal.replace(archivo)
        guardados = sorted(carpeta.glob("*.svg"), key=lambda f: f.stat().st_mtime, reverse=True)
        for f in guardados[MAX_ARCHIVOS:]:
            f.unlink(missing_ok=True)
    except OSError:
        pass
    return contenido, nombre, False
