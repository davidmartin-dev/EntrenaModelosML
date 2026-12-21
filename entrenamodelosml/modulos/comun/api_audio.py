"""Lectura de sonidos de 1 s (WAV mono de 16 kHz, como los guarda la plataforma)."""

from __future__ import annotations

from ..api import leer_audio
from .audio import ajustar


def leer_audio_ajustado(ruta):
    return ajustar(leer_audio(ruta))
