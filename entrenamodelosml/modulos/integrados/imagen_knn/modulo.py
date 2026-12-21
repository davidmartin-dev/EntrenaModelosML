"""k vecinos más cercanos (similitud del coseno) sobre embeddings de MobileNetV2 224 px."""

from __future__ import annotations

from pathlib import Path

import numpy as np

from entrenamodelosml.modulos.api import PAUSADO, Algoritmo
from entrenamodelosml.modulos.comun import bases, cache, entreno, imagen, portable

LADO = 224


def normalizar(E):
    E = np.asarray(E, dtype=np.float32)
    return E / np.maximum(np.linalg.norm(E, axis=1, keepdims=True), 1e-9)


def votar(E, memoria, etiquetas, k, n_clases):
    sim = normalizar(E) @ memoria.T
    k = min(k, memoria.shape[0])
    vecinos = np.argsort(-sim, axis=1)[:, :k]
    prob = np.zeros((len(E), n_clases), dtype=np.float32)
    for i, fila in enumerate(vecinos):
        for j in fila:
            prob[i, etiquetas[j]] += max(sim[i, j], 0) + 1e-6  # voto ponderado por el parecido
    return prob / prob.sum(axis=1, keepdims=True)


class Modulo(Algoritmo):
    def entrenar(self, datos, parametros, control, salida, punto):
        r = cache.rasgos(datos, bases.nombre_cache_mobilenet(LADO), bases.calculador_mobilenet(LADO), control,
                         0.02, 0.9, mensaje="Analizando ejemplos con la red base")
        if r is None:
            return PAUSADO
        X, y, _ = r
        entreno_idx, valid_idx = entreno.dividir(datos, parametros)
        memoria = normalizar(X[entreno_idx])
        k, n = int(parametros["vecinos"]), len(datos.clases)
        evaluar = valid_idx if len(valid_idx) else entreno_idx
        control.paso(0.95, "Midiendo aciertos")
        predichas = votar(X[evaluar], memoria, y[entreno_idx], k, n).argmax(1)
        np.savez(salida / "vecinos.npz", memoria=memoria.astype(np.float16), etiquetas=y[entreno_idx].astype(np.int16))
        entreno.guardar_json(salida, {"algoritmo": "knn_coseno", "k": k, "lado": LADO, "clases": datos.clases,
                                      "base": "mobilenet_v2_0.35_224"})
        return entreno.resultado(y[evaluar], predichas, datos.clases, not len(valid_idx))

    def predecir(self, carpeta, entradas):
        info = entreno.leer_json(carpeta)
        v = np.load(Path(carpeta) / "vecinos.npz")
        lote = np.stack([imagen.abrir(e, LADO) for e in entradas])
        E = bases.mobilenet(LADO).predict(bases.preparar_mobilenet(lote), verbose=0)
        return votar(E, v["memoria"].astype(np.float32), v["etiquetas"], info["k"], len(info["clases"])).tolist()

    def portable(self, carpeta):
        info = entreno.leer_json(carpeta)
        v = np.load(Path(carpeta) / "vecinos.npz")
        cabeza = {"tipo": "knn", "k": int(info["k"]), "memoria": portable.tabla(v["memoria"], "f16"),
                  "etiquetas": portable.tabla(v["etiquetas"], "i16")}
        return portable.modelo("imagen", info["algoritmo"], info["clases"],
                               portable.rasgos_imagen(LADO, False, 1 / 127.5, -1.0), cabeza,
                               red=portable.red_keras(bases.mobilenet(LADO)))
