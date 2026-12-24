"""Genera el conjunto de ejemplo «Movimiento» para proyectos de números (datos SIMULADOS).

Imita lo que mediría un acelerómetro de 3 ejes (en m/s²) sujeto a la cintura durante 1 segundo,
resumido en 5 números por fila, que es lo que un ESP32 puede calcular sin esfuerzo:

  media_x, media_y, media_z   media de cada eje (la gravedad cae sobre z cuando estás de pie)
  variacion                   desviación típica del módulo de la aceleración
  pico                        máximo del módulo de la aceleración

Las cuatro clases (quieto, andando, corriendo, saltando) se simulan con una señal periódica más
ruido, con la frecuencia y la amplitud típicas de cada movimiento. No son medidas reales: sirven
para probar la plataforma. Para un proyecto de verdad, que el alumnado mida con su placa.

Uso: python ejemplos/numeros_movimiento/generar.py   (reescribe los .csv de esta carpeta)
"""

from __future__ import annotations

from pathlib import Path

import numpy as np

AQUI = Path(__file__).parent
POR_CLASE = 40
MUESTRAS = 50          # 50 Hz durante 1 s
G = 9.81
# clase: (frecuencia del paso en Hz, amplitud vertical en m/s², balanceo lateral, inclinación hacia delante)
CLASES = {
    "quieto": (0.0, 0.0, 0.0, 0.0),
    "andando": (1.8, 3.0, 0.8, 0.6),
    "corriendo": (2.6, 5.0, 1.2, 1.0),
    "saltando": (2.0, 8.0, 0.4, 0.2),
}


def fila(azar: np.random.Generator, f: float, amplitud: float, balanceo: float, inclinacion: float) -> list[float]:
    t = np.arange(MUESTRAS) / MUESTRAS
    fase = azar.uniform(0, 2 * np.pi)
    f = f * azar.uniform(0.85, 1.15)
    amplitud = amplitud * azar.uniform(0.6, 1.4)
    ruido = 0.15 + 0.1 * amplitud / 12
    z = G + amplitud * np.sin(2 * np.pi * f * t + fase) + azar.normal(0, ruido, MUESTRAS)
    x = inclinacion * azar.uniform(0.5, 1.5) + balanceo * np.sin(np.pi * f * t + fase) + azar.normal(0, ruido, MUESTRAS)
    y = azar.normal(0, 0.3) + 0.5 * balanceo * np.cos(np.pi * f * t + fase) + azar.normal(0, ruido, MUESTRAS)
    modulo = np.sqrt(x ** 2 + y ** 2 + z ** 2)
    return [x.mean(), y.mean(), z.mean(), modulo.std(), modulo.max()]


def main() -> None:
    azar = np.random.default_rng(2026)
    for clase, parametros in CLASES.items():
        lineas = ["media_x,media_y,media_z,variacion,pico"]
        for _ in range(POR_CLASE):
            lineas.append(",".join(f"{v:.3f}" for v in fila(azar, *parametros)))
        (AQUI / f"{clase}.csv").write_text("\n".join(lineas) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
