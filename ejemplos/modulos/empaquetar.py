"""Crea el .zip instalable de un módulo o exportador de ejemplo: python empaquetar.py texto_centroide

El .zip lleva la carpeta del módulo (sin __pycache__) y se guarda junto a este script."""

import sys
import zipfile
from pathlib import Path

aqui = Path(__file__).resolve().parent
for nombre in sys.argv[1:] or [p.name for p in aqui.iterdir() if (p / "manifest.toml").exists()]:
    carpeta = aqui / nombre
    destino = aqui / f"{nombre}.zip"
    with zipfile.ZipFile(destino, "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(carpeta.rglob("*")):
            if f.is_file() and "__pycache__" not in f.parts:
                z.write(f, f.relative_to(aqui).as_posix())
    print(f"{destino} ({destino.stat().st_size} bytes)")
