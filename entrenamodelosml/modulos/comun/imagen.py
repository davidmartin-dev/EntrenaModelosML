"""Imágenes: carga a un tamaño fijo y aumentación (volteo, giro, zoom y brillo)."""

from __future__ import annotations

import numpy as np
from PIL import Image, ImageEnhance, ImageOps


def abrir(ruta, lado: int, gris: bool = False, azar: np.random.Generator | None = None) -> np.ndarray:
    """Matriz lado × lado × canales con valores de 0 a 255 (float32). Con `azar`, una variante aumentada."""
    with Image.open(ruta) as img:
        img = img.convert("L" if gris else "RGB")
        if azar is not None:
            img = _variante(img, azar)
        img = ImageOps.fit(img, (lado, lado))
        a = np.asarray(img, dtype=np.float32)
    return a[..., None] if gris else a


def _variante(img: Image.Image, azar: np.random.Generator) -> Image.Image:
    if azar.random() < 0.5:
        img = ImageOps.mirror(img)
    img = img.rotate(float(azar.uniform(-15, 15)), resample=Image.BILINEAR, expand=False,
                     fillcolor=0 if img.mode == "L" else (0, 0, 0))
    ancho, alto = img.size
    zoom = float(azar.uniform(0.85, 1.0))
    w, h = int(ancho * zoom), int(alto * zoom)
    x, y = int(azar.integers(0, ancho - w + 1)), int(azar.integers(0, alto - h + 1))
    img = img.crop((x, y, x + w, y + h))
    return ImageEnhance.Brightness(img).enhance(float(azar.uniform(0.8, 1.2)))
