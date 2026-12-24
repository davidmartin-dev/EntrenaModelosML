"""CNN pequeña desde cero (96×96 en grises), exportada a TFLite int8."""

from __future__ import annotations

from pathlib import Path

import numpy as np

from entrenamodelosml.modulos.api import PAUSADO, Algoritmo
from entrenamodelosml.modulos.comun import cache, entreno, imagen, portable

LADO = 96


class Modulo(Algoritmo):
    def entrenar(self, datos, parametros, control, salida, punto):
        def calcular(rutas, semillas):
            return np.stack([imagen.abrir(r, LADO, gris=True, azar=None if s is None else np.random.default_rng(s))
                             for r, s in zip(rutas, semillas)]) / 255.0

        # Las imágenes cargadas no se guardan en la caché: ocupan mucho y leerlas es rápido.
        X, y, origen = cache.rasgos(cache.sin_guardar(datos), "cnn", calcular, control, 0.0, 0.1,
                                    variantes=int(parametros["aumentacion"]), mensaje="Leyendo fotos")
        entreno_idx, valid_idx = entreno.dividir(datos, parametros)
        pos_entreno = entreno.indices_aumentados(origen, entreno_idx)
        pos_valid = entreno.solo_originales(origen, valid_idx)
        keras = entreno.tf().keras
        filtros, n = int(parametros["filtros"]), len(datos.clases)

        def construir():
            capas = [keras.Input((LADO, LADO, 1))]
            for f in (filtros, filtros * 2, filtros * 4):
                capas += [keras.layers.Conv2D(f, 3, padding="same", activation="relu"), keras.layers.MaxPooling2D()]
            capas += [keras.layers.GlobalAveragePooling2D(), keras.layers.Dropout(0.3),
                      keras.layers.Dense(n, activation="softmax")]
            return keras.Sequential(capas)

        red = entreno.entrenar_keras(construir, X[pos_entreno], y[pos_entreno],
                                     X[pos_valid] if len(pos_valid) else None, y[pos_valid] if len(pos_valid) else None,
                                     parametros["epocas"], 16, parametros["tasa"], control, punto, 0.1, 0.85)
        if red is PAUSADO:
            return PAUSADO
        evaluar = pos_valid if len(pos_valid) else entreno.solo_originales(origen, entreno_idx)
        predichas = red.predict(X[evaluar], verbose=0).argmax(1)
        red.save(salida / "red.keras")
        metricas = entreno.resultado(y[evaluar], predichas, datos.clases, not len(valid_idx))
        control.paso(0.9, "Reduciendo el modelo a números de 8 bits para la placa")
        contenido = entreno.a_tflite_int8(red, X[pos_entreno][np.random.default_rng(0).permutation(len(pos_entreno))])
        (salida / "modelo_int8.tflite").write_bytes(contenido)
        # Imágenes de calibración (píxeles de 0 a 255) para otros cuantizadores, como el de ESP-DL.
        cal = X[pos_entreno][np.random.default_rng(1).permutation(len(pos_entreno))[:64]]
        np.savez_compressed(salida / "calibracion.npz", pixeles=np.round(cal * 255).astype(np.uint8))
        pred8 = entreno.predecir_tflite(contenido, X[evaluar]).argmax(1)
        metricas["exactitud_int8"] = float((pred8 == y[evaluar]).mean()) if len(evaluar) else None
        metricas["tflite_kb"] = round(len(contenido) / 1024, 1)
        entreno.guardar_json(salida, {"algoritmo": "cnn_gris", "lado": LADO, "gris": True, "escala": 1 / 255,
                                      "clases": datos.clases, "tflite": "modelo_int8.tflite"})
        return metricas

    def predecir(self, carpeta, entradas):
        return self.cargar(carpeta)(entradas)

    def cargar(self, carpeta):
        red = entreno.tf().keras.models.load_model(Path(carpeta) / "red.keras")

        def predecir(entradas):
            X = np.stack([imagen.abrir(e, LADO, gris=True) for e in entradas]) / 255.0
            return red.predict(X, verbose=0).tolist()
        return predecir

    def portable(self, carpeta):
        info = entreno.leer_json(carpeta)
        red = entreno.tf().keras.models.load_model(Path(carpeta) / "red.keras")
        rasgos = portable.rasgos_imagen(LADO, True, 1 / 255, 0.0)
        return portable.modelo("imagen", info["algoritmo"], info["clases"], rasgos, {"tipo": "ninguna"},
                               red=portable.red_keras(red), tflite=portable.tflite_info(info["tflite"], rasgos))
