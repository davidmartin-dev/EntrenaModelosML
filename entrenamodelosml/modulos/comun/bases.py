"""Redes base preentrenadas para la transferencia de aprendizaje y sus embeddings.

- MobileNetV2 alfa 0,35 sin la capa final, con media global: 1280 valores por imagen.
  A 224 px es la misma red base que Teachable Machine (la extensión de TurboWarp solo
  necesita la capa final del proyecto); a 96 px cabe cuantizada en un ESP32 con PSRAM.
- YAMNet: 1024 valores por sonido (media de sus fragmentos de 0,96 s).
"""

from __future__ import annotations

import numpy as np

from ... import pesos
from . import entreno, imagen
from .api_audio import leer_audio_ajustado

_REDES: dict = {}


def mobilenet(lado: int):
    if lado not in _REDES:
        keras = entreno.tf().keras
        _REDES[lado] = keras.applications.MobileNetV2(
            input_shape=(lado, lado, 3), alpha=0.35, include_top=False, pooling="avg",
            weights=str(pesos.ruta(f"mobilenet_v2_0.35_{lado}")))
    return _REDES[lado]


def preparar_mobilenet(x: np.ndarray) -> np.ndarray:
    """De 0..255 a -1..1, como espera MobileNetV2."""
    return x / 127.5 - 1.0


def calculador_mobilenet(lado: int):
    """Función para cache.rasgos(): embeddings de MobileNetV2 de una lista de imágenes."""
    def calcular(rutas, semillas):
        lote = np.stack([imagen.abrir(r, lado, azar=None if s is None else np.random.default_rng(s))
                         for r, s in zip(rutas, semillas)])
        return mobilenet(lado).predict(preparar_mobilenet(lote), verbose=0, batch_size=32)
    return calcular


def nombre_cache_mobilenet(lado: int) -> str:
    return f"mobilenet_v2_0.35_{lado}"


def calculador_yamnet():
    from . import audio
    from .yamnet import embedding

    ruta = pesos.ruta("yamnet")

    def calcular(rutas, semillas):
        salida = []
        for r, s in zip(rutas, semillas):
            x = leer_audio_ajustado(r)
            if s is not None:
                x = audio.aumentar(x, np.random.default_rng(s))
            salida.append(embedding(ruta, x))
        return np.stack(salida)
    return calcular
