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
    ficha: dict = field(default_factory=dict)          # datos del registro: nombres, clases con ejemplos...

    def resumen(self) -> str:
        """Resumen técnico del modelo en Markdown (para el LEEME.md), en el idioma de la descarga."""
        return resumen_tecnico(self)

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


# --- Resumen técnico (para los LEEME.md) -------------------------------------------------

def _texto_resumen(clave: str, idioma: str, **valores) -> str:
    from ..textos import buscar, leer_textos

    global _TEXTOS_RESUMEN
    if _TEXTOS_RESUMEN is None:
        _TEXTOS_RESUMEN = leer_textos(Path(__file__).parent)
    s = buscar(_TEXTOS_RESUMEN, clave, idioma) or clave
    for k, v in valores.items():
        s = s.replace("{" + k + "}", str(v))
    return s


_TEXTOS_RESUMEN = None


def _numero(n: float, idioma: str, decimales: int = 0) -> str:
    s = f"{n:,.{decimales}f}"
    return s.replace(",", " ").replace(".", ",") if idioma.startswith("es") else s


def resumen_tecnico(e: Exportacion) -> str:
    """Ficha del modelo en Markdown, en el idioma de la descarga: tipo de datos, algoritmo,
    preparación de la entrada, clases y ejemplos de cada una."""
    f, m, idioma = e.ficha or {}, e.modelo, e.idioma

    def t(clave, **v):
        return _texto_resumen(clave, idioma, **v)

    lineas = [f"## {t('resumen.titulo')}", ""]
    if f.get("proyecto"):
        lineas.append(f"- **{t('resumen.proyecto')}**: {f['proyecto']}")
    if f.get("modelo"):
        lineas.append(f"- **{t('resumen.modelo')}**: {f['modelo']}")
    lineas.append(f"- **{t('resumen.tipo')}**: {t('resumen.tipo.' + m['tipo'])}")
    algoritmo = f.get("algoritmo") or m.get("algoritmo", "")
    if f.get("algoritmo_id"):
        algoritmo += f" (`{f['algoritmo_id']}` {f.get('algoritmo_version', '')})".replace(" )", ")")
    lineas.append(f"- **{t('resumen.algoritmo')}**: {algoritmo}")
    r = m["rasgos"]
    prep = {"bolsa": lambda: t("resumen.rasgos.bolsa", n=len(r.get("vocabulario", []))),
            "secuencia": lambda: t("resumen.rasgos.secuencia", n=r.get("largo"), v=len(r.get("vocabulario", {}))),
            "imagen": lambda: t("resumen.rasgos.imagen", lado=r.get("lado"),
                                color=t("resumen.gris" if r.get("gris") else "resumen.color")),
            "log_mel": lambda: t("resumen.rasgos.log_mel", bandas=r.get("bandas")),
            "mfcc": lambda: t("resumen.rasgos.mfcc", n=r.get("coeficientes", 0) * (2 + r.get("segmentos", 0))),
            "yamnet": lambda: t("resumen.rasgos.yamnet")}.get(r["tipo"])
    if prep:
        lineas.append(f"- **{t('resumen.preparacion')}**: {prep()}")
    if f.get("creado"):
        lineas.append(f"- **{t('resumen.entrenado')}**: {f['creado']}")
    if f.get("exactitud") is not None:
        clave = "resumen.exactitud_sin_validacion" if f.get("sin_validacion") else "resumen.exactitud"
        lineas.append(f"- **{t(clave)}**: {_numero(f['exactitud'] * 100, idioma, 1)} %")
    fichas = {c["nombre"]: c for c in f.get("clases", [])}
    con_validacion = any(c.get("validacion") is not None for c in fichas.values())
    num = lambda n: "" if n is None else _numero(n, idioma)  # noqa: E731
    lineas += ["", f"### {t('resumen.clases')}", ""]
    if con_validacion:
        lineas += [f"| {t('resumen.clase')} | {t('resumen.ejemplos')} | {t('resumen.para_aprender')} | "
                   f"{t('resumen.para_validar')} |", "|---|---:|---:|---:|"]
    else:
        lineas += [f"| {t('resumen.clase')} | {t('resumen.ejemplos')} |", "|---|---:|"]
    totales = [0, 0, 0]
    for nombre in m["clases"]:
        c = fichas.get(nombre, {})
        n, v = c.get("ejemplos"), c.get("validacion")
        a = None if n is None else n - (v or 0)
        for i, x in enumerate((n, a, v)):
            totales[i] += x or 0
        lineas.append(f"| {nombre} | {num(n)} | {num(a)} | {num(v)} |" if con_validacion else f"| {nombre} | {num(n)} |")
    if any(c.get("ejemplos") is not None for c in fichas.values()):
        tot = [f"**{_numero(x, idioma)}**" for x in totales]
        lineas.append(f"| **{t('resumen.total')}** | " + " | ".join(tot if con_validacion else tot[:1]) + " |")
    if con_validacion:
        lineas += ["", t("resumen.nota_validacion")]
    from datetime import date
    lineas += ["", t("resumen.generado", fecha=date.today().isoformat())]
    return "\n".join(lineas)
