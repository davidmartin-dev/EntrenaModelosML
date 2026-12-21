"""Transferencia de aprendizaje: embeddings de una red base (en caché) + capa final densa."""

from __future__ import annotations

import numpy as np

from ..api import PAUSADO
from . import cache, entreno

FIN_EMBEDDINGS = 0.7


def entrenar(datos, parametros, control, salida, punto, nombre_cache: str, calcular, fin: float = 1.0):
    """Calcula (o lee de la caché) los embeddings, entrena la capa final y guarda cabeza.npz.

    Devuelve (métricas, información) o PAUSADO. `información` lleva lo que necesita quien
    llama para pasos extra (índices de validación, W y b).
    """
    variantes = int(parametros.get("aumentacion", "0"))
    r = cache.rasgos(datos, nombre_cache, calcular, control, 0.02, FIN_EMBEDDINGS * fin, variantes=variantes,
                     mensaje="Analizando ejemplos con la red base")
    if r is None:
        return PAUSADO
    X, y, origen = r
    entreno_idx, valid_idx = entreno.dividir(datos, parametros)
    pos_entreno = entreno.indices_aumentados(origen, entreno_idx)
    pos_valid = entreno.solo_originales(origen, valid_idx)
    cabeza = entreno.entrenar_cabeza(
        X[pos_entreno], y[pos_entreno], X[pos_valid] if len(pos_valid) else None,
        y[pos_valid] if len(pos_valid) else None, len(datos.clases), parametros["epocas"], parametros["tasa"],
        control, punto, FIN_EMBEDDINGS * fin, fin)
    if cabeza is PAUSADO:
        return PAUSADO
    W, b = cabeza
    evaluar = pos_valid if len(pos_valid) else entreno.solo_originales(origen, entreno_idx)
    predichas = entreno.softmax_lineal(X[evaluar], W, b).argmax(1)
    np.savez(salida / "cabeza.npz", W=W, b=b)
    metricas = entreno.resultado(y[evaluar], predichas, datos.clases, not len(valid_idx),
                                 ejemplos_entrenamiento=int(len(pos_entreno)))
    return metricas, {"W": W, "b": b, "valid_idx": valid_idx, "entreno_idx": entreno_idx}
