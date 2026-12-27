"""Construcción del modelo «portable» que usan los exportadores (formato versión 1).

El modelo portable es un dict que se puede guardar en JSON y que describe, sin depender de
TensorFlow ni de scikit-learn, todo lo que hace falta para predecir:

- ``rasgos``: cómo pasar la entrada (texto, imagen o sonido) a números.
- ``red``: un grafo de capas (convoluciones, densas...) opcional.
- ``cabeza``: el clasificador final (lineal, vecinos, bosque, SVM o ninguno si la red ya da
  las probabilidades).
- ``tflite``: para las placas, el nombre del modelo int8 de la carpeta del modelo y cómo
  preparar su entrada.

El motor de referencia es ``entrenamodelosml/exportadores/motor/motor.py``; ver
docs/exportadores.md para la especificación completa.
"""

from __future__ import annotations

import base64

import numpy as np

from . import audio

VERSION = 1
LIMITE_F32 = 1_000_000  # redes con más pesos se guardan en float16 (la mitad de tamaño)


def tabla(a, tipo: str = "f32") -> dict:
    """Matriz numpy → {"tipo", "forma", "b64"} (little-endian)."""
    dtype = {"f32": "<f4", "f16": "<f2", "i32": "<i4", "i16": "<i2", "i8": "i1", "u8": "u1"}[tipo]
    a = np.ascontiguousarray(np.asarray(a).astype(dtype))
    return {"tipo": tipo, "forma": list(a.shape), "b64": base64.b64encode(a.tobytes()).decode("ascii")}


def modelo(tipo: str, algoritmo: str, clases: list[str], rasgos: dict, cabeza: dict, red: dict | None = None,
           tflite: dict | None = None) -> dict:
    return {"formato": "entrenamodelosml", "version": VERSION, "tipo": tipo, "algoritmo": algoritmo,
            "clases": list(clases), "rasgos": rasgos, "red": red, "cabeza": cabeza, "tflite": tflite}


# --- Rasgos ------------------------------------------------------------------------------

def rasgos_log_mel(media: float | None = None, desviacion: float | None = None) -> dict:
    r = {"tipo": "log_mel", "ventana": audio.VENTANA, "salto": audio.SALTO, "fft": audio.FFT,
         "bandas": audio.BANDAS, "fmin": audio.FMIN, "fmax": audio.FMAX, "eps": audio.EPS}
    if media is not None:
        r.update(media=float(media), desviacion=float(desviacion))
    return r


def rasgos_mfcc() -> dict:
    return {**rasgos_log_mel(), "tipo": "mfcc", "coeficientes": audio.N_MFCC, "segmentos": 4}


def rasgos_imagen(lado: int, gris: bool, escala: float, desplazamiento: float) -> dict:
    return {"tipo": "imagen", "lado": int(lado), "gris": bool(gris), "escala": float(escala),
            "desplazamiento": float(desplazamiento)}


# --- Cabezas -----------------------------------------------------------------------------

def cabeza_lineal(W, b) -> dict:
    return {"tipo": "lineal", "w": tabla(W), "b": tabla(b)}


def cabeza_bosque(bosque, clases_vistas) -> dict:
    arboles = []
    for est in bosque.estimators_:
        t = est.tree_
        valor = t.value[:, 0, :].astype(np.float64)
        valor = valor / np.maximum(valor.sum(1, keepdims=True), 1e-12)
        # Hacia abajo: con entradas float32, «x <= umbral» da lo mismo que con el umbral float64 de scikit-learn.
        umbral = t.threshold.astype(np.float32)
        umbral = np.where(umbral > t.threshold, np.nextafter(umbral, np.float32(-np.inf)), umbral)
        arboles.append({"izq": tabla(t.children_left, "i32"), "der": tabla(t.children_right, "i32"),
                        "rasgo": tabla(np.maximum(t.feature, 0), "i32"),
                        "umbral": tabla(umbral, "f32"), "valor": tabla(valor, "f32")})
    return {"tipo": "bosque", "arboles": arboles, "clases_vistas": [int(c) for c in clases_vistas]}


def cabeza_svm(tuberia, clases_vistas) -> dict:
    """Tubería StandardScaler + SVC(kernel="rbf", probability=True) de scikit-learn."""
    escalador, svc = tuberia[0], tuberia[-1]
    return {"tipo": "svm", "media": tabla(escalador.mean_), "escala": tabla(escalador.scale_),
            "vectores": tabla(svc.support_vectors_), "n_vectores": [int(n) for n in svc.n_support_],
            "coef": tabla(svc._dual_coef_), "sesgo": tabla(svc._intercept_), "gamma": float(svc._gamma),
            "prob_a": tabla(svc.probA_), "prob_b": tabla(svc.probB_),
            "clases_vistas": [int(c) for c in clases_vistas]}


# --- Redes de Keras ----------------------------------------------------------------------

_ACTIVACIONES = {"linear": None, "relu": "relu", "relu6": "relu6", "softmax": "softmax", "sigmoid": "sigmoide",
                 "tanh": "tanh"}


def _activacion(capa) -> str | None:
    f = getattr(capa, "activation", None)
    nombre = getattr(f, "__name__", None) or "linear"
    if nombre not in _ACTIVACIONES:
        raise ValueError(f"activación no exportable: {nombre}")
    return _ACTIVACIONES[nombre]


def _relleno_same(entrada: int, k: int, s: int) -> tuple[int, int]:
    salida = -(-entrada // s)
    total = max((salida - 1) * s + k - entrada, 0)
    return total // 2, total - total // 2


def _relleno(capa, forma) -> list[int]:
    if capa.padding == "valid":
        return [0, 0, 0, 0]
    kh, kw = (capa.pool_size if hasattr(capa, "pool_size") else capa.kernel_size)
    sh, sw = capa.strides
    t, b = _relleno_same(forma[0], kh, sh)
    i, d = _relleno_same(forma[1], kw, sw)
    return [t, b, i, d]


class _Grafo:
    def __init__(self, forma_entrada):
        self.entrada = [int(v) for v in forma_entrada]
        self.nodos: list[dict] = []
        self.formas: list[tuple] = [tuple(self.entrada)]

    def nuevo(self, nodo: dict, forma) -> int:
        self.nodos.append(nodo)
        self.formas.append(tuple(int(v) for v in forma))
        return len(self.nodos)  # el nodo 0 es la entrada

    def forma(self, i: int) -> tuple:
        return self.formas[i]


def _trazar(g: _Grafo, red, entradas: list[int]) -> list[int]:
    """Añade al grafo las capas de un modelo de Keras 3 (secuencial o funcional, anidado o no)."""
    ids = {id(t): i for t, i in zip(red.inputs, entradas)}
    for capa in red.layers:
        if type(capa).__name__ == "InputLayer":
            continue
        nodo = next((n for n in capa._inbound_nodes if all(id(t) in ids for t in n.input_tensors)), None)
        if nodo is None:
            raise ValueError(f"no se encuentra la entrada de la capa {capa.name}")
        xs = [ids[id(t)] for t in nodo.input_tensors]
        salidas = _capa(g, capa, xs)
        for t, i in zip(nodo.output_tensors, salidas):
            ids[id(t)] = i
    return [ids[id(t)] for t in red.outputs]


def _capa(g: _Grafo, capa, xs: list[int]) -> list[int]:
    tipo = type(capa).__name__
    x = xs[0]
    forma = g.forma(x)
    if tipo in ("Functional", "Sequential", "Model"):
        return _trazar(g, capa, xs)
    if tipo in ("InputLayer", "Dropout", "GaussianNoise", "SpatialDropout2D"):
        return [x]
    if tipo == "Conv2D":
        if tuple(capa.dilation_rate) != (1, 1) or getattr(capa, "groups", 1) != 1:
            raise ValueError("Conv2D con dilatación o grupos no exportable")
        w, *b = capa.get_weights()
        r = _relleno(capa, forma)
        H = (forma[0] + r[0] + r[1] - w.shape[0]) // capa.strides[0] + 1
        W = (forma[1] + r[2] + r[3] - w.shape[1]) // capa.strides[1] + 1
        return [g.nuevo({"op": "conv", "x": [x], "w": w, "b": b[0] if b else None, "paso": list(capa.strides),
                         "relleno": r, "act": _activacion(capa)}, (H, W, w.shape[3]))]
    if tipo == "DepthwiseConv2D":
        w, *b = capa.get_weights()
        if w.shape[3] != 1:
            raise ValueError("DepthwiseConv2D con multiplicador distinto de 1 no exportable")
        r = _relleno(capa, forma)
        H = (forma[0] + r[0] + r[1] - w.shape[0]) // capa.strides[0] + 1
        W = (forma[1] + r[2] + r[3] - w.shape[1]) // capa.strides[1] + 1
        return [g.nuevo({"op": "dwconv", "x": [x], "w": w, "b": b[0] if b else None, "paso": list(capa.strides),
                         "relleno": r, "act": _activacion(capa)}, (H, W, forma[2]))]
    if tipo == "BatchNormalization":
        pesos = dict(zip([v.name.split("/")[-1] for v in capa.weights], capa.get_weights()))
        gamma = pesos.get("gamma", np.ones_like(pesos["moving_mean"]))
        beta = pesos.get("beta", np.zeros_like(pesos["moving_mean"]))
        a = gamma / np.sqrt(pesos["moving_variance"] + capa.epsilon)
        return [g.nuevo({"op": "afin", "x": [x], "a": a, "c": beta - pesos["moving_mean"] * a, "act": None}, forma)]
    if tipo == "ReLU":
        if capa.negative_slope or capa.threshold:
            raise ValueError("ReLU con pendiente o umbral no exportable")
        f = "relu6" if capa.max_value == 6 else "relu" if capa.max_value is None else None
        if f is None:
            raise ValueError("ReLU con máximo distinto de 6 no exportable")
        return [g.nuevo({"op": "act", "x": [x], "act": f}, forma)]
    if tipo == "Activation":
        return [g.nuevo({"op": "act", "x": [x], "act": _activacion(capa)}, forma)]
    if tipo == "Softmax":
        return [g.nuevo({"op": "act", "x": [x], "act": "softmax"}, forma)]
    if tipo == "ZeroPadding2D":
        (t, b), (i, d) = capa.padding
        return [g.nuevo({"op": "relleno", "x": [x], "relleno": [t, b, i, d]}, (forma[0] + t + b, forma[1] + i + d,
                                                                                 forma[2]))]
    if tipo == "Add":
        return [g.nuevo({"op": "suma", "x": xs, "act": None}, forma)]
    if tipo in ("GlobalAveragePooling2D", "GlobalAveragePooling1D"):
        return [g.nuevo({"op": "media", "x": [x], "act": None}, (forma[-1],))]
    if tipo == "MaxPooling2D":
        r = _relleno(capa, forma)
        H = (forma[0] + r[0] + r[1] - capa.pool_size[0]) // capa.strides[0] + 1
        W = (forma[1] + r[2] + r[3] - capa.pool_size[1]) // capa.strides[1] + 1
        return [g.nuevo({"op": "maxpool", "x": [x], "tam": list(capa.pool_size), "paso": list(capa.strides),
                         "relleno": r, "act": None}, (H, W, forma[2]))]
    if tipo == "Dense":
        if len(forma) != 1:
            raise ValueError("Dense sobre más de una dimensión no exportable")
        w, *b = capa.get_weights()
        return [g.nuevo({"op": "densa", "x": [x], "w": w, "b": b[0] if b else None, "act": _activacion(capa)},
                        (w.shape[1],))]
    if tipo == "Rescaling":
        return [g.nuevo({"op": "afin", "x": [x], "a": np.float32(capa.scale), "c": np.float32(capa.offset),
                         "act": None}, forma)]
    if tipo == "Embedding":
        (w,) = capa.get_weights()
        return [g.nuevo({"op": "embedding", "x": [x], "w": w, "act": None}, forma + (w.shape[1],))]
    if tipo in ("Reshape", "Flatten"):
        nueva = (int(np.prod(forma)),) if tipo == "Flatten" else tuple(capa.target_shape)
        return [g.nuevo({"op": "forma", "x": [x], "forma": list(nueva), "act": None}, nueva)]
    raise ValueError(f"capa no exportable: {tipo}")


def _simplificar(g: _Grafo) -> None:
    """Junta en la convolución anterior la normalización por lotes, la activación siguiente y el
    relleno previo; así los motores hacen menos pasadas."""
    nodos = g.nodos
    usos = [0] * (len(nodos) + 1)
    for n in nodos:
        for i in n["x"]:
            usos[i] += 1
    alias = list(range(len(nodos) + 1))   # nodo eliminado → nodo que lo sustituye
    vivos = [True] * len(nodos)

    def real(i):
        while alias[i] != i:
            i = alias[i]
        return i

    for k, n in enumerate(nodos):
        n["x"] = [real(i) for i in n["x"]]
        if not n["x"] or n["x"][0] == 0:
            continue
        p = n["x"][0]
        previo = nodos[p - 1]
        if usos[p] != 1 or not vivos[p - 1]:
            continue
        if n["op"] == "afin" and previo["op"] in ("conv", "dwconv", "densa") and not previo.get("act") \
                and np.ndim(n["a"]) <= 1:
            a, c = np.asarray(n["a"], np.float64), np.asarray(n["c"], np.float64)
            w = np.asarray(previo["w"], np.float64)
            canales = w.shape[2] if previo["op"] == "dwconv" else w.shape[-1]
            a, c = np.broadcast_to(a, (canales,)), np.broadcast_to(c, (canales,))
            previo["w"] = (w * (a[:, None] if previo["op"] == "dwconv" else a)).astype(np.float32)
            b = np.asarray(previo["b"], np.float64) if previo.get("b") is not None else np.zeros(canales)
            previo["b"] = (b * a + c).astype(np.float32)
        elif n["op"] == "act" and previo["op"] in ("conv", "dwconv", "densa", "afin", "suma") \
                and not previo.get("act"):
            previo["act"] = n["act"]
        elif n["op"] in ("conv", "dwconv") and previo["op"] == "relleno" and previo["x"]:
            n["relleno"] = [a + b for a, b in zip(n["relleno"], previo["relleno"])]
            n["x"] = [previo["x"][0]]
            vivos[p - 1] = False
            continue
        else:
            continue
        vivos[k] = False
        alias[k + 1] = p
        usos[p] = usos[k + 1]
    # Renumerar los nodos que quedan.
    nuevos, numero = [], {0: 0}
    for k, n in enumerate(nodos):
        if vivos[k]:
            nuevos.append(n)
            numero[k + 1] = len(nuevos)
    for n in nuevos:
        n["x"] = [numero[real(i)] for i in n["x"]]
    g.nodos = nuevos


def _tablas(g: _Grafo, tipo: str) -> dict:
    nodos = []
    for n in g.nodos:
        n = {k: v for k, v in n.items() if v is not None}
        for k in ("w", "b", "a", "c"):
            if k in n:
                v = np.asarray(n[k], dtype=np.float32)
                n[k] = tabla(v, tipo if k == "w" else "f32") if v.ndim else float(v)
        nodos.append(n)
    return {"entrada": g.entrada, "nodos": nodos}


def red_keras(red, forma_entrada=None) -> dict:
    """Grafo portable de un modelo de Keras 3."""
    forma = forma_entrada or tuple(red.inputs[0].shape[1:])
    g = _Grafo(forma)
    _trazar(g, red, [0])
    _simplificar(g)
    pesos = sum(int(np.size(n["w"])) for n in g.nodos if n.get("w") is not None)
    return _tablas(g, "f32" if pesos <= LIMITE_F32 else "f16")


def red_cabeza(base, W, b) -> dict:
    """Red base (Keras) + capa densa con softmax como un solo grafo."""
    forma = tuple(base.inputs[0].shape[1:])
    g = _Grafo(forma)
    (salida,) = _trazar(g, base, [0])
    g.nuevo({"op": "densa", "x": [salida], "w": np.asarray(W, np.float32), "b": np.asarray(b, np.float32),
             "act": "softmax"}, (np.shape(W)[1],))
    _simplificar(g)
    pesos = sum(int(np.size(n["w"])) for n in g.nodos if n.get("w") is not None)
    return _tablas(g, "f32" if pesos <= LIMITE_F32 else "f16")


def tflite_info(nombre: str, rasgos: dict) -> dict:
    """Modelo int8 para TensorFlow Lite Micro: archivo y preparación de la entrada."""
    return {"archivo": nombre, "rasgos": rasgos}
