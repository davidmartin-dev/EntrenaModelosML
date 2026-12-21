"""Interfaz de los exportadores (versión 1).

Un exportador es una carpeta con ``manifest.toml``, ``exportador.py`` y ``locales/``.
``exportador.py`` define una clase ``Exportador`` que hereda de :class:`Base`::

    from entrenamodelosml.exportadores.api import Base

    class Exportador(Base):
        def exportar(self, e):
            ruta = e.salida / f"{e.nombre_archivo}.zip"
            ...                                   # escribir el archivo con e.modelo, e.t(...)
            return ruta

El modelo llega en el formato común (``e.modelo``, ver docs/exportadores.md) y el motor
que lo ejecuta en cada lenguaje está en ``motor/``. Los textos que van dentro de lo
exportado (bloques, comentarios, la página) salen de ``locales/`` en el idioma de quien
descarga: ``e.t("clave", variable=valor)``.
"""

from __future__ import annotations

import re
import unicodedata
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path

VERSION_API = 1
CARPETA_MOTOR = Path(__file__).parent / "motor"


class ErrorExportacion(Exception):
    """Error que se muestra al usuario tal cual (p. ej. «el modelo no cabe en la placa»)."""


@dataclass
class Exportacion:
    modelo: dict                      # modelo portable (sin el archivo tflite)
    carpeta_modelo: Path              # carpeta del modelo entrenado (para modelo_int8.tflite)
    destino: str                      # turbowarp, appinventor, esp32s3, esp32p4, unor4, python, html
    nombre: str                       # nombre del proyecto (texto libre)
    opciones: dict                    # valores de las opciones del manifiesto
    idioma: str
    t: Callable[..., str]             # textos del exportador en el idioma pedido
    salida: Path                      # carpeta vacía donde dejar el archivo
    avance: Callable[[int, int, str], None] = field(default=lambda hechos, total, fase: None)
    herramientas: dict = field(default_factory=dict)   # rutas de programas externos (arduino-cli...)

    @property
    def nombre_archivo(self) -> str:
        """Nombre del proyecto apto para archivos e identificadores: «Mis Frutas» → «mis_frutas»."""
        return identificador(self.nombre)


def identificador(texto: str, defecto: str = "modelo") -> str:
    """Minúsculas ASCII, cifras y _ (empieza por letra)."""
    s = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode().lower()
    s = re.sub(r"[^a-z0-9]+", "_", s).strip("_")[:40]
    if not s:
        return defecto
    return s if s[0].isalpha() else f"m_{s}"


def motor(nombre: str) -> str:
    """Código fuente del motor en un lenguaje: motor.py, motor.js, ..."""
    return (CARPETA_MOTOR / nombre).read_text(encoding="utf-8")


class Base:
    """Clase base de los exportadores."""

    def __init__(self, manifiesto: dict, carpeta: Path):
        self.manifiesto = manifiesto
        self.carpeta = carpeta

    def recurso(self, nombre: str) -> Path:
        """Archivo de la carpeta recursos/ del exportador."""
        return self.carpeta / "recursos" / nombre

    def exportar(self, e: Exportacion) -> Path:
        """Escribe el archivo para descargar en `e.salida` y devuelve su ruta."""
        raise NotImplementedError
