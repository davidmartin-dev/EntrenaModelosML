"""Kits escolares (2.1, experimental): lo común a las placas de los kits.

Cada placa tiene su archivo con los sensores del kit y el programa que registra datos. La página que los
recibe por el cable (`recursos/lector.html`) es la misma para todas: la placa dice quién es. Ver ADR 0028.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

from ..textos import buscar, leer_textos

RECURSOS = Path(__file__).parent / "recursos"

FILAS_POR_GRABACION = 10


def traductor(idioma: str):
    """Función que da los textos de `locales/` en ese idioma (o en castellano, si falta)."""
    textos = leer_textos(Path(__file__).parent)
    return lambda clave: buscar(textos, clave, idioma) or clave


def recurso(nombre: str) -> str:
    return (RECURSOS / nombre).read_text(encoding="utf-8")


def rellenar(texto: str, valores: dict[str, str]) -> str:
    return re.sub(r"\{\{([\w.]+)\}\}", lambda m: valores[m.group(1)], texto)


def html(texto: str) -> str:
    return texto.replace("&", "&amp;").replace("<", "&lt;").replace('"', "&quot;")


def lector(idioma: str, t, modelo: bool = False, placa: str = "") -> str:
    """Página que recibe las filas por el cable (Web Serial) y las guarda en un CSV. Funciona sin internet.
    Con `modelo`, el título y los pasos son los del programa que reconoce. `placa` («mb») cambia los textos propios de otra placa."""
    pagina = recurso("lector.html")
    fijos = {f"h.{c}": html(t(f"kits.lector_{c}")) for c in re.findall(r"\{\{h\.(\w+)\}\}", pagina)}
    vivos = {c: t(f"kits.lector_{c}") for c in re.findall(r"\bT\.(\w+)", pagina)}
    vivos |= {c: t(f"kits.lector_{c}") for c in ("falta_acelerometro", "falta_ambiente", "falta_presion", "falta_memoria")}
    if modelo:
        fijos |= {f"h.{c}": html(t(f"kits.lector_modelo_{c}")) for c in ("titulo", "paso2", "paso3")}
    if placa:
        fijos["h.paso1"], vivos["ocupado"] = html(t(f"kits.lector_{placa}_paso1")), t(f"kits.lector_{placa}_ocupado")
    return rellenar(pagina, fijos | {"idioma": idioma, "textos": json.dumps(vivos, ensure_ascii=False).replace("<", "\\u003c")})
