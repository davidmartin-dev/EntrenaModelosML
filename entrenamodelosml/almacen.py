"""Archivos de cada proyecto en disco y estadísticas de recursos.

Cada proyecto tiene su carpeta en ``<datos>/proyectos/<id>/``:

- ``instrucciones.md``: instrucciones del docente (Markdown, máx. 60 000 caracteres).
- ``datos/<clase>/...``: ejemplos de entrenamiento (fase 2).
- ``modelos/...``: modelos entrenados y exportaciones (fases 3 y 4).

Los recursos se cuentan por extensión; el espacio ocupado incluye todo lo que
hay en la carpeta del proyecto (datos, modelos e instrucciones).
"""

from __future__ import annotations

import os
import shutil
from dataclasses import dataclass
from pathlib import Path

MAX_INSTRUCCIONES = 60_000
ARCHIVO_INSTRUCCIONES = "instrucciones.md"

EXT_TEXTO = {".txt"}
EXT_IMAGEN = {".jpg", ".jpeg", ".png", ".webp", ".gif", ".bmp"}
EXT_NUMEROS = {".csv"}
EXT_AUDIO = {".wav", ".ogg", ".oga", ".webm", ".mp3", ".flac", ".m4a"}


@dataclass
class Recursos:
    textos: int = 0
    imagenes: int = 0
    audios: int = 0
    numeros: int = 0  # filas de los proyectos de números
    bytes: int = 0

    def __add__(self, otro: "Recursos") -> "Recursos":
        return Recursos(self.textos + otro.textos, self.imagenes + otro.imagenes,
                        self.audios + otro.audios, self.numeros + otro.numeros, self.bytes + otro.bytes)

    def como_dict(self) -> dict:
        return {"textos": self.textos, "imagenes": self.imagenes, "audios": self.audios, "numeros": self.numeros,
                "bytes": self.bytes}


def carpeta_proyecto(datos: Path, proyecto_id: int) -> Path:
    return Path(datos) / "proyectos" / str(int(proyecto_id))


def leer_instrucciones(datos: Path, proyecto_id: int) -> str:
    ruta = carpeta_proyecto(datos, proyecto_id) / ARCHIVO_INSTRUCCIONES
    try:
        return ruta.read_text(encoding="utf-8")
    except FileNotFoundError:
        return ""


def tiene_instrucciones(datos: Path, proyecto_id: int) -> bool:
    ruta = carpeta_proyecto(datos, proyecto_id) / ARCHIVO_INSTRUCCIONES
    return ruta.is_file() and ruta.stat().st_size > 0


def guardar_instrucciones(datos: Path, proyecto_id: int, texto: str) -> None:
    """Guarda las instrucciones de forma atómica. Un texto vacío borra el archivo."""
    carpeta = carpeta_proyecto(datos, proyecto_id)
    ruta = carpeta / ARCHIVO_INSTRUCCIONES
    texto = texto.replace("\r\n", "\n")
    if not texto.strip():
        ruta.unlink(missing_ok=True)
        return
    carpeta.mkdir(parents=True, exist_ok=True)
    temporal = ruta.with_suffix(".md.tmp")
    temporal.write_text(texto, encoding="utf-8")
    os.replace(temporal, ruta)


def recursos_proyecto(datos: Path, proyecto_id: int) -> Recursos:
    r = Recursos()
    carpeta = carpeta_proyecto(datos, proyecto_id)
    if not carpeta.is_dir():
        return r
    en_datos = carpeta / "datos"
    for raiz, _, archivos in os.walk(carpeta):
        es_dato = Path(raiz).is_relative_to(en_datos)
        for nombre in archivos:
            try:
                r.bytes += os.stat(os.path.join(raiz, nombre)).st_size
            except OSError:
                continue
            if not es_dato:
                continue
            ext = os.path.splitext(nombre)[1].lower()
            if ext in EXT_TEXTO:
                r.textos += 1
            elif ext in EXT_IMAGEN:
                r.imagenes += 1
            elif ext in EXT_AUDIO:
                r.audios += 1
            elif ext in EXT_NUMEROS:
                r.numeros += 1
    return r


def borrar_carpeta_proyecto(datos: Path, proyecto_id: int) -> None:
    shutil.rmtree(carpeta_proyecto(datos, proyecto_id), ignore_errors=True)


def disco(datos: Path) -> dict:
    uso = shutil.disk_usage(datos)
    return {"total": uso.total, "libre": uso.free}
