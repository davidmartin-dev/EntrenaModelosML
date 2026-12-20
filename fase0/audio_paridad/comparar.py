"""Genera audios de prueba, ejecuta las tres implementaciones y compara.

Uso: python comparar.py   (necesita g++ y node en el PATH)
"""

from __future__ import annotations

import subprocess
import tempfile
import wave
from pathlib import Path

import numpy as np

import referencia as ref

AQUI = Path(__file__).parent


def guardar_wav(ruta: Path, x: np.ndarray) -> None:
    with wave.open(str(ruta), "wb") as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(ref.FS)
        f.writeframes(np.clip(x * 32767, -32768, 32767).astype("<i2").tobytes())


def senales(rng) -> dict[str, np.ndarray]:
    t = np.arange(ref.FS) / ref.FS
    return {
        "silencio": np.zeros(ref.FS),
        "tono_1khz": 0.5 * np.sin(2 * np.pi * 1000 * t),
        "barrido": 0.5 * np.sin(2 * np.pi * (100 + 3500 * t) * t),
        "ruido": 0.3 * rng.standard_normal(ref.FS),
        "palmada": np.where(np.abs(t - 0.5) < 0.01, rng.standard_normal(ref.FS), 0) * 0.9,
        "saturado": np.clip(2.0 * np.sin(2 * np.pi * 440 * t), -1, 1),
    }


def main():
    ref.escribir_constantes(AQUI)
    tmp = Path(tempfile.mkdtemp())
    binario = tmp / "prueba_cpp"
    subprocess.run(["g++", "-O2", "-std=c++17", "-o", str(binario), str(AQUI / "prueba_cpp.cpp")], check=True)
    rng = np.random.default_rng(0)
    print(f"{'señal':<10} {'máx |C++ - Py|':>15} {'máx |JS - Py|':>14} {'rango Py':>18}")
    peor = 0.0
    for nombre, x in senales(rng).items():
        wav = tmp / f"{nombre}.wav"
        guardar_wav(wav, x)
        py = ref.log_mel(ref.leer_wav(str(wav)))
        subprocess.run([str(binario), str(wav), str(tmp / "c.txt")], check=True)
        subprocess.run(["node", str(AQUI / "prueba_js.js"), str(wav), str(tmp / "j.txt")], check=True)
        dc = np.abs(np.loadtxt(tmp / "c.txt") - py).max()
        dj = np.abs(np.loadtxt(tmp / "j.txt") - py).max()
        peor = max(peor, dc, dj)
        print(f"{nombre:<10} {dc:>15.2e} {dj:>14.2e} {py.min():>8.2f} a {py.max():>6.2f}")
    print(f"Diferencia máxima: {peor:.2e} (en escala logarítmica)")
    assert peor < 1e-2, "Las implementaciones no coinciden"


if __name__ == "__main__":
    main()
