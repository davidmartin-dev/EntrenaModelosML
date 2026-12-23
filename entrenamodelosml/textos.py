"""Textos traducibles de los módulos de algoritmos y de los exportadores.

Cada módulo o exportador tiene una carpeta ``locales/`` con un diccionario JSON por idioma
(``es.json``, ``en.json``...), igual que los de /locales de la interfaz. ``es.json`` es
el idioma de referencia: si a otro idioma le falta un texto, se usa el castellano.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

IDIOMA_BASE = "es"
RE_IDIOMA = re.compile(r"^[a-z]{2}(-[A-Z]{2})?$")


def idiomas_interfaz(carpeta: Path) -> list[dict[str, str]]:
    """Idiomas de la interfaz: un .json por idioma en /locales con su nombre propio en «idioma.nombre».

    Para añadir un idioma basta con copiar es.json con el código nuevo (p. ej. «pt.json») y traducirlo.
    """
    lista = []
    for f in sorted(Path(carpeta).glob("*.json")):
        if not RE_IDIOMA.match(f.stem):
            continue
        try:
            nombre = json.loads(f.read_text(encoding="utf-8")).get("idioma.nombre", f.stem)
        except (OSError, ValueError):
            continue
        lista.append({"codigo": f.stem, "nombre": nombre})
    lista.sort(key=lambda i: (i["codigo"] != IDIOMA_BASE, i["nombre"].casefold()))
    return lista


def leer_textos(carpeta: Path, problemas: list[str] | None = None) -> dict[str, dict[str, str]]:
    """Diccionarios de la carpeta locales/: {idioma: {clave: texto}}. Los errores se añaden a `problemas`."""
    textos: dict[str, dict[str, str]] = {}
    base = Path(carpeta) / "locales"
    if not base.is_dir():
        return textos
    for f in sorted(base.glob("*.json")):
        if not RE_IDIOMA.match(f.stem):
            continue
        try:
            datos = json.loads(f.read_text(encoding="utf-8"))
        except (OSError, ValueError) as e:
            if problemas is not None:
                problemas.append(f"locales/{f.name} no se puede leer: {e}")
            continue
        if not isinstance(datos, dict) or not all(isinstance(k, str) and isinstance(v, str) for k, v in datos.items()):
            if problemas is not None:
                problemas.append(f"locales/{f.name} debe ser un objeto de claves y textos")
            continue
        textos[f.stem] = datos
    return textos


def buscar(textos: dict[str, dict[str, str]], clave: str, idioma: str = IDIOMA_BASE) -> str | None:
    """Texto en el idioma pedido (o en su idioma general, «pt» para «pt-BR»), si no en castellano."""
    for i in (idioma, idioma.split("-")[0], IDIOMA_BASE):
        valor = textos.get(i, {}).get(clave)
        if valor:
            return valor
    return None
