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
    usadas = set()
    for py in (RAIZ / "entrenamodelosml").rglob("*.py"):
        usadas |= {f"error.{m}" for m in re.findall(r'ErrorApi\(\d+, "([a-z_]+)"', py.read_text(encoding="utf-8"))}
    usadas |= {"error.no_autenticado", "error.prohibido", "error.no_encontrado", "error.csrf"}
    for f in list((RAIZ / "web").rglob("*.html")) + list((RAIZ / "web").rglob("*.js")):
        texto = f.read_text(encoding="utf-8")
        usadas |= set(re.findall(r'data-i18n(?:-[a-z]+)?="([a-z0-9_.]+)"', texto))
        usadas |= set(re.findall(r'\bt\("([a-z0-9_]+\.[a-z0-9_.]*[a-z0-9])"', texto))
    faltan = sorted(usadas - set(es))
    assert not faltan, f"Claves sin traducir en es.json: {faltan}"
