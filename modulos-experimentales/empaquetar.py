"""Crea los .zip instalables de los módulos experimentales: python empaquetar.py [espdl texto_frases]

Cada .zip lleva la carpeta del módulo (sin __pycache__) y se guarda en dist/ como <id>-<versión>.zip,
listo para adjuntarlo a una release de GitHub. El administrador lo sube en Administración > Módulos."""

import sys
import tomllib
import zipfile
from pathlib import Path

aqui = Path(__file__).resolve().parent
dist = aqui / "dist"
dist.mkdir(exist_ok=True)
for nombre in sys.argv[1:] or sorted(p.name for p in aqui.iterdir() if (p / "manifest.toml").exists()):
    carpeta = aqui / nombre
    manifiesto = tomllib.loads((carpeta / "manifest.toml").read_text(encoding="utf-8"))
    destino = dist / f"{manifiesto['id']}-{manifiesto['version']}.zip"
    with zipfile.ZipFile(destino, "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(carpeta.rglob("*")):
            if f.is_file() and "__pycache__" not in f.parts:
                z.write(f, f.relative_to(aqui).as_posix())
    print(f"{destino} ({destino.stat().st_size} bytes)")
