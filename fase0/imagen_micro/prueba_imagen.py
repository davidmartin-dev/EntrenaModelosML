"""Prueba de concepto de modelos de imagen para placa y para el navegador.

Mide, en el servidor sin GPU:
- Tiempo de cálculo de embeddings por imagen (se hace una vez y se guarda).
- Tiempo de entrenamiento de la capa final con embeddings en caché.
- Exactitud en float32 y tras cuantizar a int8 (TFLite), y tamaño del modelo.

Modelos:
  A) MobileNetV2 alfa 0.35, 96x96 RGB + capa densa  -> ESP32-S3 / ESP32-P4
  B) MobileNetV2 alfa 0.35, 224x224 RGB + capa densa -> TurboWarp / App Inventor
  C) CNN pequeña desde cero, 96x96 en grises         -> placas con poca memoria

Uso: python prueba_imagen.py RUTA_IMAGENES [--por-clase 100]
(RUTA_IMAGENES con una subcarpeta por clase, como el .zip que subirá el alumnado)
"""

from __future__ import annotations

import argparse
import json
import os
import time
from pathlib import Path

import numpy as np
import tensorflow as tf

keras = tf.keras
SALIDA = Path(__file__).parent / "salida"


def cargar(ruta: Path, clases: list[str], por_clase: int, lado: int, gris: bool, semilla=0):
    rng = np.random.default_rng(semilla)
    X, y = [], []
    for c, nombre in enumerate(clases):
        archivos = sorted((ruta / nombre).glob("*.jpg"))
        for f in rng.choice(archivos, size=min(por_clase, len(archivos)), replace=False):
            img = keras.utils.load_img(f, target_size=(lado, lado),
                                       color_mode="grayscale" if gris else "rgb")
            X.append(keras.utils.img_to_array(img))
            y.append(c)
    X, y = np.array(X, dtype=np.float32), np.array(y)
    orden = rng.permutation(len(y))
    return X[orden], y[orden]


def dividir(X, y, prueba=0.3):
    n = int(len(y) * (1 - prueba))
    return X[:n], y[:n], X[n:], y[n:]


def cabeza(n_entrada, n_clases):
    return keras.Sequential([keras.Input((n_entrada,)), keras.layers.Dropout(0.2),
                             keras.layers.Dense(n_clases, activation="softmax")])


def a_tflite_int8(modelo, representativos) -> bytes:
    conv = tf.lite.TFLiteConverter.from_keras_model(modelo)
    conv.optimizations = [tf.lite.Optimize.DEFAULT]
    conv.representative_dataset = lambda: ([x[None]] for x in representativos[:100])
    conv.target_spec.supported_ops = [tf.lite.OpsSet.TFLITE_BUILTINS_INT8]
    conv.inference_input_type = tf.int8
    conv.inference_output_type = tf.int8
    return conv.convert()


def exactitud_tflite(contenido: bytes, X, y) -> float:
    interp = tf.lite.Interpreter(model_content=contenido)
    interp.allocate_tensors()
    ent, sal = interp.get_input_details()[0], interp.get_output_details()[0]
    escala, cero = ent["quantization"]
    aciertos = 0
    for x, etiqueta in zip(X, y):
        q = np.clip(np.round(x / escala + cero), -128, 127).astype(np.int8)
        interp.set_tensor(ent["index"], q[None])
        interp.invoke()
        aciertos += int(np.argmax(interp.get_tensor(sal["index"])[0]) == etiqueta)
    return aciertos / len(y)


def a_cabecera_c(contenido: bytes, nombre="modelo_tflite") -> str:
    filas = [", ".join(f"0x{b:02x}" for b in contenido[i:i + 16]) for i in range(0, len(contenido), 16)]
    return ("// Generado por EntrenaModelosML. No editar.\n#pragma once\n"
            f"alignas(16) const unsigned char {nombre}[] = {{\n  " + ",\n  ".join(filas) + "\n};\n"
            f"const unsigned int {nombre}_len = {len(contenido)};\n")


def prueba_transferencia(ruta, clases, por_clase, lado, resultados, guardar_tflite):
    t0 = time.time()
    X, y = cargar(ruta, clases, por_clase, lado, gris=False)
    t_carga = time.time() - t0
    base = keras.applications.MobileNetV2(input_shape=(lado, lado, 3), alpha=0.35,
                                          include_top=False, pooling="avg", weights="imagenet")
    prep = keras.applications.mobilenet_v2.preprocess_input
    t0 = time.time()
    E = base.predict(prep(X.copy()), batch_size=32, verbose=0)
    t_emb = (time.time() - t0) / len(y)
    Etr, ytr, Ete, yte = dividir(E, y)
    h = cabeza(E.shape[1], len(clases))
    h.compile(keras.optimizers.Adam(1e-3), loss="sparse_categorical_crossentropy", metrics=["accuracy"])
    t0 = time.time()
    h.fit(Etr, ytr, epochs=50, batch_size=16, verbose=0)
    t_cabeza = time.time() - t0
    exact = h.evaluate(Ete, yte, verbose=0)[1]
    r = {"modelo": f"MobileNetV2 0.35 {lado}px + densa", "imagenes": int(len(y)),
         "carga_s": round(t_carga, 1), "embedding_ms_por_imagen": round(1000 * t_emb, 1),
         "cabeza_50_epocas_s": round(t_cabeza, 1), "exactitud_float": round(exact, 3),
         "dim_embedding": int(E.shape[1])}
    if guardar_tflite:
        entrada = keras.Input((lado, lado, 3))
        completo = keras.Model(entrada, h(base(keras.layers.Rescaling(1 / 127.5, offset=-1)(entrada))))
        Xtr, _, Xte, _ = dividir(X, y)
        contenido = a_tflite_int8(completo, Xtr)
        r["tflite_int8_kb"] = round(len(contenido) / 1024, 1)
        r["exactitud_int8"] = round(exactitud_tflite(contenido, Xte, yte), 3)
        (SALIDA / f"mobilenet_{lado}.tflite").write_bytes(contenido)
        (SALIDA / f"mobilenet_{lado}_model_data.h").write_text(a_cabecera_c(contenido))
    else:
        # Para el navegador solo viaja la cabeza; la base es la de Teachable Machine.
        W, b = h.layers[-1].get_weights()
        (SALIDA / f"cabeza_{lado}.json").write_text(json.dumps(
            {"clases": clases, "W": W.tolist(), "b": b.tolist()}))
        r["cabeza_kb"] = round((W.size + b.size) * 4 / 1024, 1)
    resultados.append(r)
    print(r, flush=True)


def prueba_cnn_gris(ruta, clases, por_clase, resultados):
    X, y = cargar(ruta, clases, por_clase, 96, gris=True)
    Xtr, ytr, Xte, yte = dividir(X / 255.0, y)
    m = keras.Sequential([
        keras.Input((96, 96, 1)),
        keras.layers.RandomFlip("horizontal"), keras.layers.RandomRotation(0.1),
        keras.layers.Conv2D(8, 3, strides=2, activation="relu"),
        keras.layers.Conv2D(16, 3, strides=2, activation="relu"),
        keras.layers.Conv2D(32, 3, strides=2, activation="relu"),
        keras.layers.Conv2D(32, 3, strides=2, activation="relu"),
        keras.layers.GlobalAveragePooling2D(), keras.layers.Dropout(0.3),
        keras.layers.Dense(len(clases), activation="softmax")])
    m.compile(keras.optimizers.Adam(2e-3), loss="sparse_categorical_crossentropy", metrics=["accuracy"])
    t0 = time.time()
    m.fit(Xtr, ytr, epochs=40, batch_size=16, verbose=0)
    t = time.time() - t0
    exact = m.evaluate(Xte, yte, verbose=0)[1]
    contenido = a_tflite_int8(m, Xtr)
    (SALIDA / "cnn_gris_96.tflite").write_bytes(contenido)
    r = {"modelo": "CNN pequeña 96px grises", "imagenes": int(len(y)), "entrenamiento_40_epocas_s": round(t, 1),
         "exactitud_float": round(exact, 3), "tflite_int8_kb": round(len(contenido) / 1024, 1),
         "exactitud_int8": round(exactitud_tflite(contenido, Xte, yte), 3)}
    resultados.append(r)
    print(r, flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("ruta", type=Path)
    ap.add_argument("--clases", default="daisy,roses,sunflowers")
    ap.add_argument("--por-clase", type=int, default=100)
    a = ap.parse_args()
    SALIDA.mkdir(exist_ok=True)
    clases = a.clases.split(",")
    print(f"TensorFlow {tf.__version__}, {os.cpu_count()} núcleos, sin GPU: {not tf.config.list_physical_devices('GPU')}")
    resultados = []
    prueba_transferencia(a.ruta, clases, a.por_clase, 96, resultados, guardar_tflite=True)
    prueba_transferencia(a.ruta, clases, a.por_clase, 224, resultados, guardar_tflite=False)
    prueba_cnn_gris(a.ruta, clases, a.por_clase, resultados)
    (SALIDA / "resultados.json").write_text(json.dumps(resultados, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
