"""Compila la extensión de App Inventor, una .aix por idioma (los nombres de los bloques se traducen).

Uso: JAVA_HOME=/usr/lib/jvm/java-11-openjdk-amd64 python3 construir_aix.py RUTA/appinventor-sources

Necesita appinventor-sources (https://github.com/mit-cml/appinventor-sources), ant y JDK 11 o 17.
Deja las .aix en ../recursos/aix/entrenamodelosml-<idioma>.aix (se guardan en el repositorio:
el servidor de la plataforma no necesita compilar nada).
"""

import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
LOCALES = AQUI.parent / "locales"
DESTINO = AQUI.parent / "recursos" / "aix"


def generar(idioma: str, carpeta: Path) -> None:
    textos = json.loads((LOCALES / f"{idioma}.json").read_text(encoding="utf-8"))
    base = json.loads((LOCALES / "es.json").read_text(encoding="utf-8"))
    plantilla = (AQUI / "EntrenaModelosML.java.plantilla").read_text(encoding="utf-8")

    def texto(m):
        clave = m.group(1)
        valor = textos.get(clave) or base[clave]
        return valor.replace("\\", "\\\\").replace('"', '\\"')

    codigo = re.sub(r"\{\{(aix\.\w+)\}\}", texto, plantilla)
    paquete = carpeta / "es" / "entrenamodelosml"
    paquete.mkdir(parents=True, exist_ok=True)
    (paquete / "EntrenaModelosML.java").write_text(codigo, encoding="utf-8")
    for java in (AQUI / "es" / "entrenamodelosml").glob("*.java"):
        shutil.copy(java, paquete / java.name)


def main() -> None:
    fuentes = Path(sys.argv[1]).resolve() / "appinventor" / "components"
    DESTINO.mkdir(parents=True, exist_ok=True)
    for archivo in sorted(LOCALES.glob("*.json")):
        idioma = archivo.stem
        destino_src = fuentes / "src" / "es"
        shutil.rmtree(destino_src, ignore_errors=True)
        generar(idioma, fuentes / "src")
        shutil.rmtree(fuentes / "build" / "extensions", ignore_errors=True)
        shutil.rmtree(fuentes / "build" / "externalComponents", ignore_errors=True)
        shutil.rmtree(fuentes / "build" / "externalComponents-class", ignore_errors=True)
        subprocess.run(["ant", "extensions"], cwd=fuentes, check=True)
        aix = fuentes / "build" / "extensions" / "es.entrenamodelosml.aix"
        shutil.copy(aix, DESTINO / f"entrenamodelosml-{idioma}.aix")
        print(f"{idioma}: {aix.stat().st_size / 1024:.1f} KB")
    shutil.rmtree(fuentes / "src" / "es", ignore_errors=True)


if __name__ == "__main__":
    main()
