"""Los diccionarios de /locales deben tener las mismas claves, y toda clave
usada en el código (API, HTML y JavaScript) debe existir en es.json."""

import json
import re
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
LOCALES = RAIZ / "locales"


def _cargar(nombre):
    return json.loads((LOCALES / nombre).read_text(encoding="utf-8"))


def test_mismas_claves_en_todos_los_idiomas():
    es = _cargar("es.json")
    for f in LOCALES.glob("*.json"):
        otras = _cargar(f.name)
        assert set(otras) == set(es), f"{f.name}: faltan {set(es) - set(otras)}; sobran {set(otras) - set(es)}"


def test_claves_usadas_existen():
    es = _cargar("es.json")
    espacios = {k.split(".")[0] for k in es}
    usadas = set()
    for py in (RAIZ / "entrenamodelosml").rglob("*.py"):
        codigo = py.read_text(encoding="utf-8")
        usadas |= {f"error.{m}" for m in re.findall(r'ErrorApi\(\d+, "([a-z_]+)"', codigo)}
        usadas |= {f"error.{m}" for m in re.findall(r'ErrorMedio\("([a-z_]+)"\)', codigo)}
        usadas |= {f"error.{m}" for m in re.findall(r'rechazar\([^()]+, "([a-z_]+)"\)', codigo)}
    usadas |= {"error.no_autenticado", "error.prohibido", "error.no_encontrado", "error.csrf"}
    for f in list((RAIZ / "web").rglob("*.html")) + list((RAIZ / "web").rglob("*.js")):
        texto = f.read_text(encoding="utf-8")
        usadas |= set(re.findall(r'data-i18n(?:-[a-z]+)?="([a-z0-9_.]+)"', texto))
        usadas |= set(re.findall(r'\bt\("([a-z0-9_]+\.[a-z0-9_.]*[a-z0-9])"', texto))
        # Claves escritas como cadena en otro sitio (p. ej. t(c ? "a.b" : "a.c") o { clave: "error.x" }).
        usadas |= {m for m in re.findall(r'"([a-z_]+(?:\.[a-z0-9_]+)+)"', texto) if m.split(".")[0] in espacios and not m.endswith("_")}
    faltan = sorted(usadas - set(es))
    assert not faltan, f"Claves sin traducir en es.json: {faltan}"


def test_claves_dinamicas():
    """Claves que el código compone con el tipo de proyecto o el origen del ejemplo."""
    es = _cargar("es.json")
    for tipo in ("texto", "imagen", "audio"):
        for prefijo in ("tipo", "editor.nueva_clase_ejemplo", "editor.crea_primera_clase", "editor.arrastra_aqui"):
            assert f"{prefijo}.{tipo}" in es
    for tipo in ("imagen", "audio"):
        assert f"editor.consejo_fondo.{tipo}" in es
    for origen in ("archivo", "camara", "microfono", "zip", "frases"):
        assert f"origen_ejemplo.{origen}" in es
    for clave in ("usuario", "proyecto", "grupo"):
        assert f"panel.identidad_{clave}" in es
