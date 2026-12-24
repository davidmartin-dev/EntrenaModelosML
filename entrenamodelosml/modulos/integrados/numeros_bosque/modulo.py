"""Bosque aleatorio de scikit-learn: muchos árboles que votan."""

from __future__ import annotations

from entrenamodelosml.modulos.comun import numeros, portable


class Modulo(numeros.AlgoritmoNumeros):
    def crear(self, parametros, n_clases):
        from sklearn.ensemble import RandomForestClassifier

        return RandomForestClassifier(n_estimators=int(parametros["arboles"]),
                                      max_depth=int(parametros["profundidad"]), random_state=1, n_jobs=1)

    def extra(self, info, clasificador, columnas, clases):
        return {"importancias": numeros.importancias(clasificador, columnas)}

    def cabeza(self, info, clasificador):
        return portable.cabeza_bosque(clasificador, info["clases_vistas"])
