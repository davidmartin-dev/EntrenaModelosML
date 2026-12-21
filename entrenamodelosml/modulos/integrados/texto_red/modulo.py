"""Red neuronal pequeña para texto: embedding aprendido + media + capa densa (Keras)."""

from __future__ import annotations

from pathlib import Path

import numpy as np

from entrenamodelosml.modulos.api import PAUSADO, Algoritmo, leer_texto
from entrenamodelosml.modulos.comun import entreno, portable, texto

LARGO = 20  # palabras por frase como máximo


class Modulo(Algoritmo):
    def entrenar(self, datos, parametros, control, salida, punto):
        control.paso(0.02, "Leyendo frases")
        frases = [leer_texto(r) for r, _ in datos.ejemplos]
        y = np.array(datos.etiquetas)
        entreno_idx, valid_idx = entreno.dividir(datos, parametros)
        vocab = texto.crear_vocabulario([frases[i] for i in entreno_idx], parametros["max_vocabulario"])
        X = texto.secuencias(frases, vocab, LARGO)
        control.paso(0.05, "Preparando la red")
        tf = entreno.tf()
        keras = tf.keras
        n_vocab, dim, n = len(vocab) + 2, int(parametros["dimension"]), len(datos.clases)

        def construir():
            return keras.Sequential([
                keras.Input((LARGO,), dtype="int32"),
                keras.layers.Embedding(n_vocab, dim, mask_zero=False),
                keras.layers.GlobalAveragePooling1D(),
                keras.layers.Dense(n, activation="softmax"),
            ])

        red = entreno.entrenar_keras(construir, X[entreno_idx], y[entreno_idx],
                                     X[valid_idx] if len(valid_idx) else None, y[valid_idx] if len(valid_idx) else None,
                                     parametros["epocas"], 16, parametros["tasa"], control, punto, 0.05, 0.95)
        if red is PAUSADO:
            return PAUSADO
        evaluar = valid_idx if len(valid_idx) else entreno_idx
        predichas = red.predict(X[evaluar], verbose=0).argmax(1)
        red.save(salida / "red.keras")
        entreno.guardar_json(salida, {"algoritmo": "red_texto", "clases": datos.clases, "largo": LARGO,
                                      "vocabulario": vocab})
        return entreno.resultado(y[evaluar], predichas, datos.clases, not len(valid_idx), vocabulario=len(vocab))

    def predecir(self, carpeta, entradas):
        return self.cargar(carpeta)(entradas)

    def cargar(self, carpeta):
        info = entreno.leer_json(carpeta)
        red = entreno.tf().keras.models.load_model(Path(carpeta) / "red.keras")

        def predecir(entradas):
            X = texto.secuencias([texto.texto_de(e) for e in entradas], info["vocabulario"], info["largo"])
            return red.predict(X, verbose=0).tolist()
        return predecir

    def portable(self, carpeta):
        info = entreno.leer_json(carpeta)
        red = entreno.tf().keras.models.load_model(Path(carpeta) / "red.keras")
        rasgos = {"tipo": "secuencia", "vocabulario": info["vocabulario"], "largo": info["largo"],
                  "desconocida": 1, "relleno": 0}
        return portable.modelo("texto", info["algoritmo"], info["clases"], rasgos, {"tipo": "ninguna"},
                               red=portable.red_keras(red))
