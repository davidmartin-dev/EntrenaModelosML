"""Árbol de decisión de scikit-learn: preguntas del tipo «¿temperatura ≤ 21,5?» que se pueden
dibujar en la ficha y seguir con el dedo."""

from __future__ import annotations

from types import SimpleNamespace

from entrenamodelosml.modulos.comun import numeros, portable


class Modulo(numeros.AlgoritmoNumeros):
    def crear(self, parametros, n_clases):
        from sklearn.tree import DecisionTreeClassifier

        return DecisionTreeClassifier(max_depth=int(parametros["profundidad"]),
                                      min_samples_leaf=int(parametros["minimo_hoja"]), random_state=1)

    def extra(self, info, clasificador, columnas, clases):
        return {"arbol": numeros.dibujo_arbol(clasificador, columnas, clases, info["clases_vistas"],
                                              info["media"], info["escala"]),
                "importancias": numeros.importancias(clasificador, columnas),
                "profundidad_real": int(clasificador.get_depth()), "hojas": int(clasificador.get_n_leaves())}

    def cabeza(self, info, clasificador):
        return portable.cabeza_bosque(SimpleNamespace(estimators_=[clasificador]), info["clases_vistas"])
