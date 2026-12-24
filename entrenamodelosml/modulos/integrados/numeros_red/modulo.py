"""Red neuronal pequeña (perceptrón multicapa de scikit-learn, sin TensorFlow)."""

from __future__ import annotations

import warnings

from entrenamodelosml.modulos.comun import numeros


class Modulo(numeros.AlgoritmoNumeros):
    def crear(self, parametros, n_clases):
        from sklearn.exceptions import ConvergenceWarning
        from sklearn.neural_network import MLPClassifier

        warnings.filterwarnings("ignore", category=ConvergenceWarning)
        capas = (int(parametros["neuronas"]),) * int(parametros["capas"])
        return MLPClassifier(hidden_layer_sizes=capas, activation="relu", alpha=float(parametros["regularizacion"]),
                             max_iter=int(parametros["iteraciones"]), random_state=1)

    def extra(self, info, clasificador, columnas, clases):
        return {"iteraciones": int(clasificador.n_iter_)}

    def cabeza(self, info, clasificador):
        return {"tipo": "ninguna"}

    def red(self, info, clasificador):
        return numeros.red_mlp(clasificador, len(info["clases"]), info["clases_vistas"])
