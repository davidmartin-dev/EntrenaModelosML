"""Caché de rasgos por ejemplo (embeddings, log-mel...): se calculan una vez y se guardan.

La carpeta la da la plataforma (`datos.cache`, dentro de la carpeta del proyecto). Cada
ejemplo se identifica por el nombre de su archivo (el id del ejemplo) y su fecha, que no
cambian aunque se mueva de clase. Las variantes aumentadas llevan el sufijo «_a<n>».
"""

from __future__ import annotations

from pathlib import Path

import numpy as np


def rasgos(datos, nombre: str, calcular, control, inicio: float, fin: float, variantes: int = 0,
           lote: int = 32, mensaje: str = "Preparando ejemplos"):
    """Devuelve (X, y, origen) con los rasgos de todos los ejemplos y, si `variantes` > 0,
    también de sus variantes aumentadas. `origen[i]` es el índice del ejemplo original.

    calcular(rutas, semillas) → matriz de rasgos; semilla None = sin aumentar.
    Devuelve None si se pide pausa (lo calculado queda en la caché).
    """
    carpeta = Path(datos.cache) / nombre if getattr(datos, "cache", None) else None
    if carpeta:
        carpeta.mkdir(parents=True, exist_ok=True)
    tareas = []  # (índice del ejemplo, variante)
    for i in range(len(datos.ejemplos)):
        tareas.append((i, 0))
        tareas += [(i, v) for v in range(1, variantes + 1)]
    resultado: list = [None] * len(tareas)
    pendientes = []
    for j, (i, v) in enumerate(tareas):
        archivo = _archivo(carpeta, datos.ejemplos[i][0], v) if carpeta else None
        if archivo and archivo.exists():
            try:
                resultado[j] = np.load(archivo)
                continue
            except (OSError, ValueError):
                pass
        pendientes.append(j)
    hechos = len(tareas) - len(pendientes)
    for k in range(0, len(pendientes), lote):
        trozo = pendientes[k:k + lote]
        rutas = [datos.ejemplos[tareas[j][0]][0] for j in trozo]
        semillas = [None if tareas[j][1] == 0 else _semilla(rutas[n], tareas[j][1]) for n, j in enumerate(trozo)]
        matriz = calcular(rutas, semillas)
        for n, j in enumerate(trozo):
            resultado[j] = np.asarray(matriz[n], dtype=np.float32)
            if carpeta:
                np.save(_archivo(carpeta, rutas[n], tareas[j][1]), resultado[j])
        hechos += len(trozo)
        if control.paso(inicio + (fin - inicio) * hechos / len(tareas),
                        f"{mensaje}: {hechos} de {len(tareas)}") == "pausar":
            return None
    if carpeta:
        _limpiar(carpeta, {_archivo(carpeta, r, 0).stem for r, _ in datos.ejemplos})
    X = np.stack(resultado) if resultado else np.zeros((0, 0), dtype=np.float32)
    origen = np.array([i for i, _ in tareas], dtype=int)
    y = np.array([datos.ejemplos[i][1] for i in origen], dtype=int)
    return X, y, origen


def _limpiar(carpeta: Path, en_uso: set[str]) -> None:
    """Borra los rasgos de ejemplos que ya no se usan (borrados o enviados a la papelera).
    Las variantes aumentadas de los ejemplos en uso se conservan aunque no se pidan ahora."""
    for f in carpeta.glob("*.npy"):
        if f.stem.split("_a")[0] not in en_uso:
            f.unlink(missing_ok=True)


def _archivo(carpeta: Path, ruta, variante: int) -> Path:
    # El id del ejemplo y la fecha del archivo: si un id se reutiliza tras borrar, no se confunde.
    base = f"{Path(ruta).stem}-{Path(ruta).stat().st_mtime_ns}"
    return carpeta / (f"{base}.npy" if variante == 0 else f"{base}_a{variante}.npy")


def _semilla(ruta, variante: int) -> int:
    import zlib

    return zlib.crc32(f"{Path(ruta).stem}:{variante}".encode())


def sin_guardar(datos):
    """Copia de `datos` sin carpeta de caché (rasgos baratos de calcular o que ocupan mucho)."""
    from dataclasses import replace

    return replace(datos, cache=None)
