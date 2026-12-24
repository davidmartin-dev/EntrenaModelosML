"""Crea los .zip instalables de los módulos experimentales: python empaquetar.py [espdl texto_frases]

Cada .zip lleva la carpeta del módulo (sin __pycache__) y, en los exportadores espdl y espnn, la
carpeta común comun_idf/ dentro de ella. Se guarda en dist/ como <id>-<versión>.zip,
listo para adjuntarlo a una release de GitHub. El administrador lo sube en Administración > Módulos."""

import sys
import tomllib
import zipfile
from pathlib import Path

aqui = Path(__file__).resolve().parent
CON_COMUN = {"espdl", "espnn"}               # usan el programa de comun_idf/


def archivos(nombre: str) -> dict[str, Path]:
    """{ruta dentro del .zip: archivo} del módulo `nombre`."""
    carpetas = {nombre: aqui / nombre}
    if nombre in CON_COMUN:
        carpetas[f"{nombre}/comun_idf"] = aqui / "comun_idf"
    return {f"{destino}/{f.relative_to(carpeta).as_posix()}": f for destino, carpeta in carpetas.items()
            for f in sorted(carpeta.rglob("*")) if f.is_file() and "__pycache__" not in f.parts}


def main():
    dist = aqui / "dist"
    dist.mkdir(exist_ok=True)
    for nombre in sys.argv[1:] or sorted(p.name for p in aqui.iterdir() if (p / "manifest.toml").exists()):
        manifiesto = tomllib.loads((aqui / nombre / "manifest.toml").read_text(encoding="utf-8"))
        destino = dist / f"{manifiesto['id']}-{manifiesto['version']}.zip"
        with zipfile.ZipFile(destino, "w", zipfile.ZIP_DEFLATED) as z:
            for ruta, f in archivos(nombre).items():
                z.write(f, ruta)
        print(f"{destino} ({destino.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
