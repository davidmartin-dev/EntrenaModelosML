"""Especificación de referencia del preprocesado de audio (log-mel).

Entrada: 1 s de audio mono a 16 kHz (16000 muestras int16, ffmpeg lo garantiza
al subir el archivo). Salida: matriz de 49 tramas x 40 bandas mel en float32.

Parámetros:
- Ventana de Hann de 480 muestras (30 ms) rellena con ceros hasta 512 (FFT).
- Salto de 320 muestras (20 ms) -> 49 tramas, sin relleno en los bordes.
- Espectro de potencia |X|^2 de 257 bins.
- 40 filtros mel triangulares (fórmula HTK) entre 20 Hz y 7600 Hz.
- log(energía + 1e-6).

Este script también genera las constantes compartidas (ventana y banco de
filtros) para C++ (`mel_constantes.h`) y JavaScript (`mel_constantes.json`),
para que las tres implementaciones usen exactamente los mismos números.
"""

from __future__ import annotations

import json
import sys
import wave
from pathlib import Path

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


def hz_a_mel(f):
    return 2595.0 * np.log10(1.0 + f / 700.0)


def mel_a_hz(m):
    return 700.0 * (10.0 ** (m / 2595.0) - 1.0)


def ventana_hann() -> np.ndarray:
    n = np.arange(VENTANA)
    return (0.5 - 0.5 * np.cos(2 * np.pi * n / VENTANA)).astype(np.float32)


def banco_mel() -> np.ndarray:
    """Matriz BANDAS x BINS de pesos triangulares."""
    puntos = mel_a_hz(np.linspace(hz_a_mel(FMIN), hz_a_mel(FMAX), BANDAS + 2))
    frec_bins = np.arange(BINS) * FS / FFT
    banco = np.zeros((BANDAS, BINS), dtype=np.float32)
    for b in range(BANDAS):
        izq, centro, der = puntos[b], puntos[b + 1], puntos[b + 2]
        subida = (frec_bins - izq) / (centro - izq)
        bajada = (der - frec_bins) / (der - centro)
        banco[b] = np.maximum(0, np.minimum(subida, bajada))
    return banco


def log_mel(audio_int16: np.ndarray) -> np.ndarray:
    x = audio_int16[:N_MUESTRAS].astype(np.float32) / 32768.0
    x = np.pad(x, (0, max(0, N_MUESTRAS - len(x))))
    w, banco = ventana_hann(), banco_mel()
    salida = np.zeros((TRAMAS, BANDAS), dtype=np.float32)
    for t in range(TRAMAS):
        trama = np.zeros(FFT, dtype=np.float32)
        trama[:VENTANA] = x[t * SALTO: t * SALTO + VENTANA] * w
        potencia = np.abs(np.fft.rfft(trama)) ** 2
        salida[t] = np.log(banco @ potencia + EPS)
    return salida


def leer_wav(ruta: str) -> np.ndarray:
    with wave.open(ruta) as f:
        assert f.getframerate() == FS and f.getnchannels() == 1 and f.getsampwidth() == 2
        return np.frombuffer(f.readframes(f.getnframes()), dtype=np.int16)


def escribir_constantes(carpeta: Path) -> None:
    w, banco = ventana_hann(), banco_mel()
    # Para la placa solo guardamos el tramo no nulo de cada filtro (ahorra memoria).
    inicios, longitudes, pesos = [], [], []
    for fila in banco:
        nz = np.nonzero(fila)[0]
        inicios.append(int(nz[0]))
        longitudes.append(int(nz[-1] - nz[0] + 1))
        pesos.extend(fila[nz[0]: nz[-1] + 1].tolist())
    datos = {"fs": FS, "ventana": VENTANA, "fft": FFT, "salto": SALTO, "bandas": BANDAS,
             "tramas": TRAMAS, "eps": EPS, "hann": w.tolist(),
             "mel_inicio": inicios, "mel_longitud": longitudes, "mel_pesos": pesos}
    (carpeta / "mel_constantes.json").write_text(json.dumps(datos))

    def arr(nombre, tipo, valores):
        cuerpo = ",".join(f"{v!r}f" if tipo == "float" else str(v) for v in valores)
        return f"static const {tipo} {nombre}[{len(valores)}] = {{{cuerpo}}};\n"

    h = ["// Generado por referencia.py. No editar.\n#pragma once\n",
         f"#define MEL_FS {FS}\n#define MEL_VENTANA {VENTANA}\n#define MEL_FFT {FFT}\n",
         f"#define MEL_SALTO {SALTO}\n#define MEL_BANDAS {BANDAS}\n#define MEL_TRAMAS {TRAMAS}\n",
         f"#define MEL_EPS {EPS!r}f\n",
         arr("MEL_HANN", "float", [float(v) for v in w]),
         arr("MEL_INICIO", "int", inicios), arr("MEL_LONGITUD", "int", longitudes),
         arr("MEL_PESOS", "float", [float(np.float32(v)) for v in pesos])]
    (carpeta / "mel_constantes.h").write_text("".join(h))


if __name__ == "__main__":
    carpeta = Path(__file__).parent
    if sys.argv[1:2] == ["constantes"]:
        escribir_constantes(carpeta)
    else:
        np.savetxt(sys.argv[2], log_mel(leer_wav(sys.argv[1])), fmt="%.7g")
