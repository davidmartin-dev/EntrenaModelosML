"""Base común de los algoritmos de números (filas de sensores, medidas...).

Cada ejemplo es una fila con el mismo número de columnas. Antes de aprender, cada columna se
normaliza (se le resta su media y se divide entre su desviación), y esa normalización se guarda
con el modelo: así una columna en grados y otra en milímetros pesan lo mismo, y el modelo
descargado hace exactamente la misma cuenta que el servidor (rasgos «vector» del formato portable).

Un módulo de números hereda de :class:`AlgoritmoNumeros` y define:

- ``crear(parametros, n_clases)``: el clasificador de scikit-learn sin entrenar.
- ``cabeza(clasificador, X)``: el clasificador en el formato portable (o ``red``, ver MLP).
- opcionalmente ``extra(clasificador, datos)``: datos para la ficha (dibujo del árbol...).
"""

from __future__ import annotations

import pickle
from pathlib import Path

import numpy as np

from ..api import Algoritmo, ErrorModulo, leer_numeros
from . import entreno, portable


def matriz(datos) -> tuple[np.ndarray, np.ndarray]:
    filas = [leer_numeros(r) for r, _ in datos.ejemplos]
    dimensiones = {len(f) for f in filas}
    if len(dimensiones) != 1:
        raise ErrorModulo("Todas las filas deben tener el mismo número de columnas.")
    return np.asarray(filas, dtype=np.float64), np.asarray(datos.etiquetas, dtype=int)


def normalizador(X: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    media = X.mean(0)
    escala = X.std(0)
    escala[escala < 1e-9] = 1.0   # columnas constantes: no se escalan
    return media.astype(np.float32), escala.astype(np.float32)


def normalizar(X, media, escala) -> np.ndarray:
    return ((np.asarray(X, dtype=np.float32) - media) / escala).astype(np.float32)


def rasgos_vector(columnas: list[str], media, escala) -> dict:
    return {"tipo": "vector", "dimension": len(columnas), "columnas": list(columnas),
            "media": portable.tabla(media), "escala": portable.tabla(escala)}


# --- k vecinos (euclídea) -----------------------------------------------------------------
# Se calcula a mano, igual que en los motores de los exportadores, para que el servidor y las
# descargas den exactamente los mismos porcentajes.

def knn_probabilidades(memoria: np.ndarray, etiquetas: np.ndarray, k: int, n_clases: int, x) -> np.ndarray:
    d = np.sqrt(((memoria.astype(np.float64) - np.asarray(x, dtype=np.float64)) ** 2).sum(1))
    vecinos = np.argsort(d, kind="stable")[:min(k, len(d))]
    p = np.zeros(n_clases)
    for j in vecinos:
        p[etiquetas[j]] += 1.0 / (d[j] + 1e-6)
    return p / p.sum()


# --- Árbol para la ficha ------------------------------------------------------------------

MAX_NODOS_DIBUJO = 63   # árbol completo de profundidad 5


def dibujo_arbol(arbol, columnas: list[str], clases: list[str], clases_vistas, media, escala) -> dict:
    """Árbol de decisión como preguntas sobre las columnas, con los umbrales en sus unidades."""
    t = arbol.tree_
    contador = [0]

    def nodo(i: int, profundidad: int) -> dict:
        contador[0] += 1
        valor = t.value[i, 0, :]
        reparto = (valor / max(valor.sum(), 1e-12)).tolist()
        clase = clases[int(clases_vistas[int(np.argmax(valor))])]
        n = int(t.n_node_samples[i])
        if t.children_left[i] < 0:
            return {"clase": clase, "ejemplos": n, "seguridad": round(max(reparto), 3)}
        if contador[0] >= MAX_NODOS_DIBUJO:
            return {"clase": clase, "ejemplos": n, "seguridad": round(max(reparto), 3), "recortado": True}
        f = int(t.feature[i])
        umbral = float(t.threshold[i]) * float(escala[f]) + float(media[f])
        return {"columna": columnas[f], "umbral": float(f"{umbral:.4g}" if abs(umbral) < 1000 else f"{umbral:.1f}"), "ejemplos": n,
                "si": nodo(int(t.children_left[i]), profundidad + 1),
                "no": nodo(int(t.children_right[i]), profundidad + 1)}

    return nodo(0, 0)


def importancias(clasificador, columnas: list[str]) -> list[dict]:
    valores = getattr(clasificador, "feature_importances_", None)
    if valores is None:
        return []
    orden = np.argsort(-valores, kind="stable")
    return [{"columna": columnas[i], "importancia": round(float(valores[i]), 4)} for i in orden]


# --- Base de los módulos --------------------------------------------------------------------

class AlgoritmoNumeros(Algoritmo):
    clave = "numeros"

    def crear(self, parametros: dict, n_clases: int):
        raise NotImplementedError

    def cabeza(self, info: dict, clasificador) -> dict:
        raise NotImplementedError

    def red(self, info: dict, clasificador) -> dict | None:
        return None

    def extra(self, info: dict, clasificador, columnas: list[str], clases: list[str]) -> dict:
        return {}

    def escalado(self, X: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        """Media y escala con las que se normaliza cada columna."""
        return normalizador(X)

    def ajustar(self, clasificador) -> None:
        """Retoques del clasificador ya entrenado, antes de guardarlo y de medir sus aciertos."""

    def probabilidades(self, info: dict, clasificador, Xn: np.ndarray) -> np.ndarray:
        parcial = clasificador.predict_proba(Xn)
        prob = np.zeros((len(Xn), len(info["clases"])))
        prob[:, info["clases_vistas"]] = parcial
        return prob

    # --- Comunes ---

    def entrenar(self, datos, parametros, control, salida, punto):
        control.paso(0.05, "Leyendo las filas")
        X, y = matriz(datos)
        columnas = list(datos.columnas or [f"x{i + 1}" for i in range(X.shape[1])])
        if len(columnas) != X.shape[1]:
            columnas = [f"x{i + 1}" for i in range(X.shape[1])]
        entreno_idx, valid_idx = entreno.dividir(datos, parametros)
        if len(set(y[entreno_idx])) < 2:
            raise ErrorModulo("Hacen falta ejemplos de al menos dos clases para entrenar.")
        media, escala = self.escalado(X[entreno_idx])
        Xn = normalizar(X, media, escala)
        control.paso(0.2, "Aprendiendo")
        clasificador = self.crear(parametros, len(datos.clases))
        clasificador.fit(Xn[entreno_idx], y[entreno_idx])
        self.ajustar(clasificador)
        info = {"algoritmo": self.manifiesto["id"], "clases": datos.clases, "columnas": columnas,
                "clases_vistas": [int(c) for c in clasificador.classes_],
                "media": media.tolist(), "escala": escala.tolist(), "parametros": dict(parametros)}
        info.update(self.guardar_extra(clasificador, Xn[entreno_idx], y[entreno_idx]))
        with open(Path(salida) / "clasificador.pkl", "wb") as f:
            pickle.dump(clasificador, f)
        entreno.guardar_json(salida, info)
        control.paso(0.85, "Midiendo aciertos")
        evaluar = valid_idx if len(valid_idx) else entreno_idx
        predichas = np.argmax(self.probabilidades(info, clasificador, Xn[evaluar]), axis=1)
        return entreno.resultado(y[evaluar], predichas, datos.clases, not len(valid_idx), columnas=len(columnas),
                                 **self.extra(info, clasificador, columnas, datos.clases))

    def guardar_extra(self, clasificador, Xn, y) -> dict:
        return {}

    def _abrir(self, carpeta):
        info = entreno.leer_json(carpeta)
        with open(Path(carpeta) / "clasificador.pkl", "rb") as f:
            clasificador = pickle.load(f)  # noqa: S301 - archivo generado por la propia plataforma
        return info, clasificador

    def _filas(self, info, entradas) -> np.ndarray:
        filas = [leer_numeros(e) for e in entradas]
        n = len(info["columnas"])
        if any(len(f) != n for f in filas):
            raise ErrorModulo(f"Cada fila debe tener {n} números.")
        return normalizar(np.asarray(filas, dtype=np.float64), np.asarray(info["media"], np.float32),
                          np.asarray(info["escala"], np.float32))

    def cargar(self, carpeta):
        info, clasificador = self._abrir(carpeta)
        return lambda entradas: self.probabilidades(info, clasificador, self._filas(info, entradas)).tolist()

    def predecir(self, carpeta, entradas):
        return self.cargar(carpeta)(entradas)

    def portable(self, carpeta):
        info, clasificador = self._abrir(carpeta)
        rasgos = rasgos_vector(info["columnas"], np.asarray(info["media"], np.float32),
                               np.asarray(info["escala"], np.float32))
        return portable.modelo("numeros", info["algoritmo"], info["clases"], rasgos,
                               self.cabeza(info, clasificador), red=self.red(info, clasificador))


class Vecinos:
    """k vecinos con distancia euclídea sobre las filas normalizadas (ver knn_probabilidades)."""

    def __init__(self, k: int, n_clases: int):
        self.k, self.n_clases = int(k), int(n_clases)

    def fit(self, X, y):
        self.memoria = np.asarray(X, dtype=np.float32)
        self.etiquetas = np.asarray(y, dtype=int)
        self.classes_ = np.unique(self.etiquetas)
        return self

    def probabilidades(self, X) -> np.ndarray:
        return np.stack([knn_probabilidades(self.memoria, self.etiquetas, self.k, self.n_clases, x) for x in X])


def red_mlp(mlp, n_clases: int, clases_vistas) -> dict:
    """MLPClassifier de scikit-learn (ReLU) como grafo de capas densas con softmax al final.
    Con dos clases scikit-learn usa una sola salida logística: se pasa a dos salidas (-z/2, z/2),
    cuyo softmax es exactamente la sigmoide de z. Las clases sin ejemplos reciben un sesgo muy bajo."""
    if mlp.activation != "relu":
        raise ValueError("solo se exporta la activación ReLU")
    g = portable._Grafo((mlp.coefs_[0].shape[0],))
    x = 0
    for w, b in zip(mlp.coefs_[:-1], mlp.intercepts_[:-1]):
        x = g.nuevo({"op": "densa", "x": [x], "w": np.asarray(w, np.float32), "b": np.asarray(b, np.float32),
                     "act": "relu"}, (w.shape[1],))
    w, b = np.asarray(mlp.coefs_[-1], np.float64), np.asarray(mlp.intercepts_[-1], np.float64)
    if w.shape[1] == 1:
        w, b = np.hstack([-w / 2, w / 2]), np.array([-b[0] / 2, b[0] / 2])
    W = np.zeros((w.shape[0], n_clases))
    B = np.full(n_clases, -60.0)
    W[:, list(clases_vistas)], B[list(clases_vistas)] = w, b
    g.nuevo({"op": "densa", "x": [x], "w": W.astype(np.float32), "b": B.astype(np.float32), "act": "softmax"},
            (n_clases,))
    return portable._tablas(g, "f32")
