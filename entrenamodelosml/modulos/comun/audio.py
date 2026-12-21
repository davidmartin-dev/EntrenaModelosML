"""Rasgos de audio: log-mel según la especificación de la fase 0 (audio_paridad), MFCC y aumentación.

Entrada: 1 s mono a 16 kHz (16000 muestras). log-mel: ventana de Hann de 480 muestras rellena a
512, salto de 320 (49 tramas), 40 filtros mel HTK entre 20 y 7600 Hz, log(energía + 1e-6).
"""

from __future__ import annotations

from functools import lru_cache

import numpy as np

FS = 16000
N_MUESTRAS = 16000
VENTANA = 480
FFT = 512
SALTO = 320
BANDAS = 40
FMIN, FMAX = 20.0, 7600.0
EPS = 1e-6
TRAMAS = 1 + (N_MUESTRAS - VENTANA) // SALTO  # 49
BINS = FFT // 2 + 1
N_MFCC = 13


def _hz_a_mel(f):
    return 2595.0 * np.log10(1.0 + f / 700.0)


def _mel_a_hz(m):
    return 700.0 * (10.0 ** (m / 2595.0) - 1.0)


@lru_cache(maxsize=1)
def ventana_hann() -> np.ndarray:
    n = np.arange(VENTANA)
    return (0.5 - 0.5 * np.cos(2 * np.pi * n / VENTANA)).astype(np.float32)


@lru_cache(maxsize=1)
def banco_mel() -> np.ndarray:
    puntos = _mel_a_hz(np.linspace(_hz_a_mel(FMIN), _hz_a_mel(FMAX), BANDAS + 2))
    frec_bins = np.arange(BINS) * FS / FFT
    banco = np.zeros((BANDAS, BINS), dtype=np.float32)
    for b in range(BANDAS):
        izq, centro, der = puntos[b], puntos[b + 1], puntos[b + 2]
        subida = (frec_bins - izq) / (centro - izq)
        bajada = (der - frec_bins) / (der - centro)
        banco[b] = np.maximum(0, np.minimum(subida, bajada))
    return banco


def ajustar(audio: np.ndarray) -> np.ndarray:
    """Recorta o rellena con silencio hasta 1 s."""
    x = np.asarray(audio, dtype=np.float32)[:N_MUESTRAS]
    return np.pad(x, (0, N_MUESTRAS - len(x)))


def log_mel(audio: np.ndarray) -> np.ndarray:
    """Matriz TRAMAS × BANDAS (49 × 40) en float32. `audio` en float entre -1 y 1."""
    x = ajustar(audio)
    idx = np.arange(TRAMAS)[:, None] * SALTO + np.arange(VENTANA)[None, :]
    tramas = np.zeros((TRAMAS, FFT), dtype=np.float32)
    tramas[:, :VENTANA] = x[idx] * ventana_hann()
    potencia = np.abs(np.fft.rfft(tramas, axis=1)) ** 2
    return np.log(potencia @ banco_mel().T + EPS).astype(np.float32)


@lru_cache(maxsize=1)
def _dct() -> np.ndarray:
    """DCT-II ortonormal BANDAS → N_MFCC."""
    n = np.arange(BANDAS)
    k = np.arange(N_MFCC)[:, None]
    m = np.cos(np.pi / BANDAS * (n + 0.5) * k) * np.sqrt(2.0 / BANDAS)
    m[0] /= np.sqrt(2.0)
    return m.astype(np.float32)


def rasgos_mfcc(audio: np.ndarray, segmentos: int = 4) -> np.ndarray:
    """Resumen de los MFCC: media y desviación en todo el segundo y media en `segmentos` tramos."""
    mfcc = log_mel(audio) @ _dct().T  # TRAMAS × N_MFCC
    partes = [mfcc.mean(0), mfcc.std(0)]
    for trozo in np.array_split(mfcc, segmentos):
        partes.append(trozo.mean(0))
    return np.concatenate(partes).astype(np.float32)


def aumentar(audio: np.ndarray, azar: np.random.Generator) -> np.ndarray:
    """Variante del sonido: desplazamiento de hasta 0,1 s, volumen entre 0,7 y 1,3 y algo de ruido."""
    x = ajustar(audio)
    desplazamiento = int(azar.integers(-1600, 1601))
    x = np.roll(x, desplazamiento)
    if desplazamiento > 0:
        x[:desplazamiento] = 0
    elif desplazamiento < 0:
        x[desplazamiento:] = 0
    x = x * azar.uniform(0.7, 1.3) + azar.normal(0, 0.003, size=x.shape).astype(np.float32)
    return np.clip(x, -1, 1).astype(np.float32)
