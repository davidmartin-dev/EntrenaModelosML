"""Prepara los conjuntos de datos de ejemplo como .zip listos para importar en un proyecto.

  texto_asistente.zip  4 clases × 30 frases escritas para este proyecto (carpeta texto_asistente/)
  numeros_movimiento.zip  4 clases × 40 filas de acelerómetro SIMULADAS (carpeta numeros_movimiento/)
  imagen_flores.zip    3 clases × 60 fotos de «flower_photos» (TensorFlow, CC BY 2.0, autores en CREDITOS.txt)
  audio_ordenes.zip    4 clases × 60 grabaciones de 1 s de «Speech Commands» (Google, CC BY 4.0)

Uso: python ejemplos/preparar.py SALIDA [--flores CARPETA] [--ordenes CARPETA]
Si no se indican las carpetas, se descargan los originales (218 MB y 182 MB).
Cada .zip se importa con «Importar .zip» en el editor de un proyecto del tipo correspondiente.
"""

from __future__ import annotations

import argparse
import io
import random
import tarfile
import tempfile
import urllib.request
import zipfile
from pathlib import Path

AQUI = Path(__file__).parent
URL_FLORES = "https://storage.googleapis.com/download.tensorflow.org/example_images/flower_photos.tgz"
URL_ORDENES = "https://storage.googleapis.com/download.tensorflow.org/data/mini_speech_commands.zip"
FLORES = {"margarita": "daisy", "girasol": "sunflowers", "tulipan": "tulips"}
ORDENES = {"yes": "yes", "no": "no", "left": "left", "right": "right"}
POR_CLASE = 60


def _descargar(url: str, destino: Path) -> Path:
    print(f"Descargando {url}…")
    archivo = destino / url.rsplit("/", 1)[1]
    urllib.request.urlretrieve(url, archivo)
    if archivo.suffix == ".tgz":
        with tarfile.open(archivo) as t:
            t.extractall(destino, filter="data")
        return destino / "flower_photos"
    with zipfile.ZipFile(archivo) as z:
        z.extractall(destino)
    return destino / "mini_speech_commands"


def texto(salida: Path) -> Path:
    zipf = salida / "texto_asistente.zip"
    with zipfile.ZipFile(zipf, "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted((AQUI / "texto_asistente").glob("*.txt")):
            z.write(f, f"{f.stem}/{f.name}")
    return zipf


def numeros(salida: Path) -> Path:
    zipf = salida / "numeros_movimiento.zip"
    with zipfile.ZipFile(zipf, "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted((AQUI / "numeros_movimiento").glob("*.csv")):
            z.write(f, f"{f.stem}/{f.name}")
    return zipf


def imagenes(salida: Path, carpeta: Path) -> Path:
    azar = random.Random(0)
    zipf = salida / "imagen_flores.zip"
    creditos = {}
    for linea in (carpeta / "LICENSE.txt").read_text(encoding="utf-8").splitlines():
        ruta, _, autor = linea.partition(" ")
        if ruta.endswith(".jpg"):
            creditos[ruta] = autor
    lineas = ["Fotos de «flower_photos» (TensorFlow). Licencia CC BY 2.0. Autores:"]
    with zipfile.ZipFile(zipf, "w", zipfile.ZIP_STORED) as z:
        for clase, original in FLORES.items():
            fotos = sorted((carpeta / original).glob("*.jpg"))
            for f in azar.sample(fotos, POR_CLASE):
                z.write(f, f"{clase}/{f.name}")
                lineas.append(f"{clase}/{f.name}: {creditos.get(f'{original}/{f.name}', '')}")
        z.writestr("CREDITOS.txt", "\n".join(lineas) + "\n")
    return zipf


def audios(salida: Path, carpeta: Path) -> Path:
    azar = random.Random(0)
    zipf = salida / "audio_ordenes.zip"
    with zipfile.ZipFile(zipf, "w", zipfile.ZIP_DEFLATED) as z:
        for clase, original in ORDENES.items():
            for f in azar.sample(sorted((carpeta / original).glob("*.wav")), POR_CLASE):
                z.write(f, f"{clase}/{f.name}")
        z.writestr("CREDITOS.txt", "Grabaciones de «Speech Commands» (Google, Warden 2018). Licencia CC BY 4.0.\n"
                                   "https://www.tensorflow.org/datasets/catalog/speech_commands\n")
    return zipf


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("salida", type=Path)
    ap.add_argument("--flores", type=Path)
    ap.add_argument("--ordenes", type=Path)
    a = ap.parse_args()
    a.salida.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        flores = a.flores or _descargar(URL_FLORES, Path(tmp))
        ordenes = a.ordenes or _descargar(URL_ORDENES, Path(tmp))
        for z in (texto(a.salida), numeros(a.salida), imagenes(a.salida, flores), audios(a.salida, ordenes)):
            print(f"{z}: {z.stat().st_size / 1e6:.1f} MB")
