"""Ayudas para entrenar: división en entrenamiento y validación, métricas y redes Keras con pausa."""

from __future__ import annotations

import json
import os
from pathlib import Path

import numpy as np

from ..api import PAUSADO, metricas

OPCIONES_VALIDACION = [
    {"valor": "0", "etiqueta": {"es": "Ninguno", "en": "None"}},
    {"valor": "20", "etiqueta": {"es": "20 %", "en": "20%"}},
    {"valor": "30", "etiqueta": {"es": "30 %", "en": "30%"}},
]


def dividir(datos, parametros: dict) -> tuple[np.ndarray, np.ndarray]:
    proporcion = int(parametros.get("validacion", "20")) / 100
    entreno, validacion = datos.dividir(proporcion)
    return np.array(entreno, dtype=int), np.array(validacion, dtype=int)


def resultado(reales, predichas, clases, sin_validacion: bool, **extra) -> dict:
    r = metricas([int(v) for v in reales], [int(v) for v in predichas], clases)
    r["sin_validacion"] = bool(sin_validacion)
    r.update(extra)
    return r


def guardar_json(carpeta: Path, datos: dict, nombre: str = "modelo.json") -> None:
    (Path(carpeta) / nombre).write_text(json.dumps(datos, ensure_ascii=False), encoding="utf-8")


def leer_json(carpeta: Path, nombre: str = "modelo.json") -> dict:
    return json.loads((Path(carpeta) / nombre).read_text(encoding="utf-8"))


# --- TensorFlow ------------------------------------------------------------------------

def tf():
    """Importa TensorFlow limitando los hilos al reparto de la cola (EMML_HILOS)."""
    os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "2")
    import tensorflow

    hilos = int(os.environ.get("EMML_HILOS", "0") or 0)
    if hilos and not getattr(tf, "_configurado", False):
        try:
            tensorflow.config.threading.set_intra_op_parallelism_threads(hilos)
            tensorflow.config.threading.set_inter_op_parallelism_threads(min(2, hilos))
        except RuntimeError:
            pass  # ya inicializado
        tf._configurado = True
    return tensorflow


def entrenar_keras(construir, X, y, Xv, yv, epocas: int, lote: int, tasa: float, control, punto: Path,
                   inicio: float = 0.0, fin: float = 1.0, semilla: int = 1):
    """Entrena una red Keras época a época informando del progreso.

    construir() → modelo sin compilar. Si se pide pausa, guarda el modelo (con el estado del
    optimizador) y la época en `punto` y devuelve PAUSADO; al reanudar sigue desde ahí.
    Devuelve el modelo entrenado.
    """
    t = tf()
    keras = t.keras
    punto = Path(punto)
    archivo, estado = punto / "red.keras", punto / "red.json"
    epoca_inicial = 0
    if archivo.exists() and estado.exists():
        modelo = keras.models.load_model(archivo)
        epoca_inicial = json.loads(estado.read_text())["epoca"]
    else:
        keras.utils.set_random_seed(semilla)
        modelo = construir()
        modelo.compile(optimizer=keras.optimizers.Adam(tasa), loss="sparse_categorical_crossentropy",
                       metrics=["accuracy"])
    pausado = {"si": False}

    class Informe(keras.callbacks.Callback):
        def on_epoch_end(self, epoca, logs=None):
            logs = logs or {}
            texto = f"Época {epoca + 1} de {epocas}: acierto {logs.get('accuracy', 0):.0%}"
            if "val_accuracy" in logs:
                texto += f", validación {logs['val_accuracy']:.0%}"
            if control.paso(inicio + (fin - inicio) * (epoca + 1) / epocas, texto) == "pausar" and epoca + 1 < epocas:
                punto.mkdir(parents=True, exist_ok=True)
                self.model.save(archivo)
                estado.write_text(json.dumps({"epoca": epoca + 1}))
                pausado["si"] = True
                self.model.stop_training = True

    validacion = (Xv, yv) if Xv is not None and len(Xv) else None
    modelo.fit(X, y, batch_size=lote, epochs=epocas, initial_epoch=epoca_inicial, validation_data=validacion,
               callbacks=[Informe()], verbose=0, shuffle=True)
    return PAUSADO if pausado["si"] else modelo


def a_tflite_int8(modelo, representativos) -> bytes:
    """Convierte a TFLite con entrada, salida y pesos int8 (placas ESP32)."""
    t = tf()
    conv = t.lite.TFLiteConverter.from_keras_model(modelo)
    conv.optimizations = [t.lite.Optimize.DEFAULT]
    conv.representative_dataset = lambda: ([x[None].astype(np.float32)] for x in representativos[:100])
    conv.target_spec.supported_ops = [t.lite.OpsSet.TFLITE_BUILTINS_INT8]
    conv.inference_input_type = t.int8
    conv.inference_output_type = t.int8
    return conv.convert()


def predecir_tflite(contenido_o_ruta, X) -> np.ndarray:
    """Probabilidades con un modelo TFLite int8 (para medir la exactitud tras cuantizar)."""
    from ai_edge_litert.interpreter import Interpreter

    if isinstance(contenido_o_ruta, (str, Path)):
        interp = Interpreter(model_path=str(contenido_o_ruta))
    else:
        interp = Interpreter(model_content=contenido_o_ruta)
    interp.allocate_tensors()
    ent, sal = interp.get_input_details()[0], interp.get_output_details()[0]
    e_escala, e_cero = ent["quantization"]
    s_escala, s_cero = sal["quantization"]
    salida = []
    for x in X:
        q = np.clip(np.round(x / e_escala + e_cero), -128, 127).astype(np.int8)
        interp.set_tensor(ent["index"], q[None])
        interp.invoke()
        salida.append((interp.get_tensor(sal["index"])[0].astype(np.float32) - s_cero) * s_escala)
    return np.array(salida)


def regresion_logistica(regularizacion: float, **kw):
    """LogisticRegression con la regularización como «alpha» (scikit-learn ≥ 1.8) o como C = 1/alpha."""
    import inspect

    from sklearn.linear_model import LogisticRegression

    if "alpha" in inspect.signature(LogisticRegression).parameters:
        return LogisticRegression(alpha=regularizacion, **kw)
    return LogisticRegression(C=1.0 / regularizacion, **kw)


def indices_aumentados(origen: np.ndarray, indices: np.ndarray) -> np.ndarray:
    """Posiciones de X (originales y variantes) cuyos ejemplos originales están en `indices`."""
    return np.nonzero(np.isin(origen, indices))[0]


def solo_originales(origen: np.ndarray, indices: np.ndarray) -> np.ndarray:
    """Posición de la versión original (sin aumentar) de cada ejemplo de `indices`."""
    primera = {}
    for pos, o in enumerate(origen):
        primera.setdefault(int(o), pos)
    return np.array([primera[int(i)] for i in indices], dtype=int)


def entrenar_cabeza(X, y, Xv, yv, n_clases, epocas, tasa, control, punto, inicio, fin):
    """Capa densa con softmax sobre embeddings (con dropout al entrenar). Devuelve (W, b) o PAUSADO."""
    keras = tf().keras

    def construir():
        return keras.Sequential([keras.Input((X.shape[1],)), keras.layers.Dropout(0.2),
                                 keras.layers.Dense(n_clases, activation="softmax")])

    red = entrenar_keras(construir, X, y, Xv, yv, epocas, 32, tasa, control, punto, inicio, fin)
    if red is PAUSADO:
        return PAUSADO
    W, b = red.layers[-1].get_weights()
    return W.astype(np.float32), b.astype(np.float32)


def softmax_lineal(E, W, b) -> np.ndarray:
    z = np.asarray(E, dtype=np.float32) @ W + b
    z = np.exp(z - z.max(axis=1, keepdims=True))
    return z / z.sum(axis=1, keepdims=True)


PARAMETRO_AUMENTACION = "aumentacion"
