"""Las traducciones están completas y conservan los marcadores ({n}, {{aix.x}}, [MARCA]...)."""

import subprocess
import sys
from pathlib import Path

from entrenamodelosml.textos import idiomas_interfaz, idiomas_revisados

RAIZ = Path(__file__).resolve().parents[1]


def test_herramienta_comprobar():
    r = subprocess.run([sys.executable, str(RAIZ / "herramientas" / "traducir.py"), "comprobar"],
                       capture_output=True, text=True, cwd=RAIZ)
    assert r.returncode == 0, r.stdout + r.stderr


def test_documentacion_montada():
    r = subprocess.run([sys.executable, str(RAIZ / "herramientas" / "documentos" / "traducciones.py"), "comprobar"],
                       capture_output=True, text=True, cwd=RAIZ)
    assert r.returncode == 0, r.stdout + r.stderr


def test_nueve_idiomas_y_estado_de_revision():
    idiomas = {i["codigo"]: i for i in idiomas_interfaz(RAIZ / "locales")}
    assert set(idiomas) == {"es", "en", "ca", "eu", "gl", "de", "fr", "it", "pt"}
    assert idiomas["es"]["revisado"]
    assert {i for i, d in idiomas.items() if d["revisado"]} == {"es"} | idiomas_revisados(RAIZ / "locales")


def test_estado_ausente(tmp_path):
    (tmp_path / "es.json").write_text('{"idioma.nombre": "Español"}', encoding="utf-8")
    (tmp_path / "de.json").write_text('{"idioma.nombre": "Deutsch"}', encoding="utf-8")
    assert [(i["codigo"], i["revisado"]) for i in idiomas_interfaz(tmp_path)] == [("es", True), ("de", False)]
