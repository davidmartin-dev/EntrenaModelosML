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
    destino: str                      # turbowarp, appinventor, esp32s3, esp32p4, unor4, micropython, python, html, esp32s3_espdl...
    nombre: str                       # nombre del proyecto (texto libre)
    opciones: dict                    # valores de las opciones del manifiesto
    idioma: str
    t: Callable[..., str]             # textos del exportador en el idioma pedido
    salida: Path                      # carpeta vacía donde dejar el archivo
    avance: Callable[[int, int, str], None] = field(default=lambda hechos, total, fase: None)
    herramientas: dict = field(default_factory=dict)   # programas externos que ofrece el servidor (ninguno)
    ficha: dict = field(default_factory=dict)          # datos del registro: nombres, clases con ejemplos...

    def resumen(self) -> str:
        """Resumen técnico del modelo en Markdown (para el LEEME.md), en el idioma de la descarga."""
        return resumen_tecnico(self)

    def resumen_html(self) -> str:
        """Resumen técnico del modelo como fragmento HTML, en el idioma de la descarga."""
        return resumen_html(self)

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
    # Coma decimal y espacio de millares en todos los idiomas de la plataforma salvo el inglés.
    return s if idioma.startswith("en") else s.replace(",", " ").replace(".", ",")


def datos_resumen(e: Exportacion) -> dict:
    """Ficha del modelo, en el idioma de la descarga, lista para escribirla en Markdown o HTML:
    tipo de datos, algoritmo, preparación de la entrada, clases y ejemplos de cada una."""
    from datetime import date

    f, m, idioma = e.ficha or {}, e.modelo, e.idioma

    def t(clave, **v):
        return _texto_resumen(clave, idioma, **v)

    datos = []  # (etiqueta, valor, código o None)
    if f.get("proyecto"):
        datos.append((t("resumen.proyecto"), f["proyecto"], None))
    if f.get("modelo"):
        datos.append((t("resumen.modelo"), f["modelo"], None))
    datos.append((t("resumen.tipo"), t("resumen.tipo." + m["tipo"]), None))
    codigo = (f["algoritmo_id"], f.get("algoritmo_version", "")) if f.get("algoritmo_id") else None
    datos.append((t("resumen.algoritmo"), f.get("algoritmo") or m.get("algoritmo", ""), codigo))
    r = m["rasgos"]
    prep = {"bolsa": lambda: t("resumen.rasgos.bolsa", n=len(r.get("vocabulario", []))),
            "secuencia": lambda: t("resumen.rasgos.secuencia", n=r.get("largo"), v=len(r.get("vocabulario", {}))),
            "imagen": lambda: t("resumen.rasgos.imagen", lado=r.get("lado"),
                                color=t("resumen.gris" if r.get("gris") else "resumen.color")),
            "log_mel": lambda: t("resumen.rasgos.log_mel", bandas=r.get("bandas")),
            "mfcc": lambda: t("resumen.rasgos.mfcc", n=r.get("coeficientes", 0) * (2 + r.get("segmentos", 0))),
            "yamnet": lambda: t("resumen.rasgos.yamnet"),
            "vector": lambda: t("resumen.rasgos.vector", n=r.get("dimension"),
                                columnas=", ".join(r.get("columnas") or []))}.get(r["tipo"])
    if prep:
        datos.append((t("resumen.preparacion"), prep(), None))
    if f.get("creado"):
        datos.append((t("resumen.entrenado"), f["creado"], None))
    if f.get("exactitud") is not None:
        clave = "resumen.exactitud_sin_validacion" if f.get("sin_validacion") else "resumen.exactitud"
        datos.append((t(clave), f"{_numero(f['exactitud'] * 100, idioma, 1)} %", None))

    fichas = {c["nombre"]: c for c in f.get("clases", [])}
    con_validacion = any(c.get("validacion") is not None for c in fichas.values())
    num = lambda n: "" if n is None else _numero(n, idioma)  # noqa: E731
    columnas = [t("resumen.clase"), t("resumen.ejemplos")]
    if con_validacion:
        columnas += [t("resumen.para_aprender"), t("resumen.para_validar")]
    filas, totales = [], [0, 0, 0]
    for nombre in m["clases"]:
        c = fichas.get(nombre, {})
        n, v = c.get("ejemplos"), c.get("validacion")
        a = None if n is None else n - (v or 0)
        for i, x in enumerate((n, a, v)):
            totales[i] += x or 0
        filas.append([nombre] + [num(x) for x in ((n, a, v) if con_validacion else (n,))])
    total = None
    if any(c.get("ejemplos") is not None for c in fichas.values()):
        total = [t("resumen.total")] + [_numero(x, idioma) for x in totales[:len(columnas) - 1]]
    return {"titulo": t("resumen.titulo"), "datos": datos, "titulo_clases": t("resumen.clases"),
            "columnas": columnas, "filas": filas, "total": total,
            "nota": t("resumen.nota_validacion") if con_validacion else None,
            "generado": t("resumen.generado", fecha=date.today().isoformat())}


def resumen_tecnico(e: Exportacion) -> str:
    """Ficha del modelo en Markdown (para los LEEME.md)."""
    d = datos_resumen(e)
    lineas = [f"## {d['titulo']}", ""]
    for etiqueta, valor, codigo in d["datos"]:
        extra = f" (`{codigo[0]}` {codigo[1]})".replace(" )", ")") if codigo else ""
        lineas.append(f"- **{etiqueta}**: {valor}{extra}")
    lineas += ["", f"### {d['titulo_clases']}", "", "| " + " | ".join(d["columnas"]) + " |",
               "|---|" + "---:|" * (len(d["columnas"]) - 1)]
    lineas += ["| " + " | ".join(f) + " |" for f in d["filas"]]
    if d["total"]:
        lineas.append("| " + " | ".join(f"**{x}**" for x in d["total"]) + " |")
    if d["nota"]:
        lineas += ["", d["nota"]]
    lineas += ["", d["generado"]]
    return "\n".join(lineas)


def resumen_html(e: Exportacion) -> str:
    """Ficha del modelo como fragmento HTML (para la página única)."""
    from html import escape

    d = datos_resumen(e)
    partes = [f"<h2>{escape(d['titulo'])}</h2>", '<dl class="ficha">']
    for etiqueta, valor, codigo in d["datos"]:
        extra = f" (<code>{escape(codigo[0])}</code> {escape(codigo[1])})".replace(" )", ")") if codigo else ""
        partes.append(f"<dt>{escape(etiqueta)}</dt><dd>{escape(str(valor))}{extra}</dd>")
    partes += ["</dl>", f"<h3>{escape(d['titulo_clases'])}</h3>", '<table class="clases">', "<thead><tr>"]
    partes += [f'<th scope="col">{escape(c)}</th>' for c in d["columnas"]]
    partes.append("</tr></thead><tbody>")
    for fila in d["filas"]:
        partes.append(f'<tr><th scope="row">{escape(fila[0])}</th>'
                      + "".join(f"<td>{escape(x)}</td>" for x in fila[1:]) + "</tr>")
    partes.append("</tbody>")
    if d["total"]:
        partes.append(f'<tfoot><tr><th scope="row">{escape(d["total"][0])}</th>'
                      + "".join(f"<td>{escape(x)}</td>" for x in d["total"][1:]) + "</tr></tfoot>")
    partes.append("</table>")
    if d["nota"]:
        partes.append(f'<p class="suave">{escape(d["nota"])}</p>')
    partes.append(f'<p class="suave">{escape(d["generado"])}</p>')
    return "\n".join(partes)
