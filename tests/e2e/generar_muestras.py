"""Genera los archivos de ejemplo que usa recorrido_fase2.mjs.

Uso: python tests/e2e/generar_muestras.py carpeta_muestras   (necesita Pillow y ffmpeg)
"""

import random
import subprocess
import sys
import zipfile
from pathlib import Path

from PIL import Image, ImageDraw

carpeta = Path(sys.argv[1] if len(sys.argv) > 1 else "muestras")
carpeta.mkdir(parents=True, exist_ok=True)
random.seed(1)


def foto(ruta, color, forma):
    gris = random.randint(200, 255)
    img = Image.new("RGB", (640, 480), (gris, gris, gris))
    d = ImageDraw.Draw(img)
    x, y, r = random.randint(100, 400), random.randint(80, 250), random.randint(60, 110)
    (d.ellipse if forma == "c" else d.rectangle)([x, y, x + r * 1.5, y + r * 1.5], fill=color)
    img.save(ruta, "JPEG", quality=88)


for i in range(12):
    foto(carpeta / f"fresa_{i}.jpg", (200 + random.randint(0, 50), 20, 30), "c")
for i in range(6):
    foto(carpeta / f"platano_{i}.jpg", (240, 210, 40), "r")
with zipfile.ZipFile(carpeta / "frutas.zip", "w") as z:
    for i in range(6):
        foto(carpeta / f"limon_{i}.jpg", (230, 240, 60), "c")
        z.write(carpeta / f"limon_{i}.jpg", f"frutas/limon/{i}.jpg")
    for i in range(4):
        z.write(carpeta / f"platano_{i}.jpg", f"frutas/platano/z{i}.jpg")
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "lavfi", "-i", "sine=f=880:d=4",
                str(carpeta / "palmas.ogg")], check=True)
(carpeta / "frases_saludo.txt").write_text("hola\nbuenos días\n¿qué tal?\nhey\nbuenas tardes\n", encoding="utf-8")
