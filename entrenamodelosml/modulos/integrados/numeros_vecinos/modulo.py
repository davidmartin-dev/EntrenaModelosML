"""k vecinos más cercanos (distancia euclídea sobre las filas normalizadas)."""

from __future__ import annotations

import numpy as np

from entrenamodelosml.modulos.comun import numeros, portable


class Modulo(numeros.AlgoritmoNumeros):
    def crear(self, parametros, n_clases):
        return numeros.Vecinos(int(parametros["vecinos"]), n_clases)

    def probabilidades(self, info, clasificador, Xn):
        return clasificador.probabilidades(Xn)

    def cabeza(self, info, clasificador):
        return {"tipo": "knn", "metrica": "euclidea", "k": int(clasificador.k),
                "memoria": portable.tabla(clasificador.memoria),
                "etiquetas": portable.tabla(np.asarray(clasificador.etiquetas), "i32")}
