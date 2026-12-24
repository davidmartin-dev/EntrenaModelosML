"""log-mel (49 × 40) + CNN pequeña, exportada a TFLite int8."""

from __future__ import annotations

from pathlib import Path

import numpy as np

from entrenamodelosml.modulos.api import PAUSADO, Algoritmo
from entrenamodelosml.modulos.comun import audio, cache, entreno, portable
from entrenamodelosml.modulos.comun.api_audio import leer_audio_ajustado


def calcular(rutas, semillas):
    salida = []
    for r, s in zip(rutas, semillas):
        x = leer_audio_ajustado(r)
        if s is not None:
            x = audio.aumentar(x, np.random.default_rng(s))
        salida.append(audio.log_mel(x))
    return np.stack(salida)


class Modulo(Algoritmo):
    def entrenar(self, datos, parametros, control, salida, punto):
        r = cache.rasgos(datos, "log_mel_49x40", calcular, control, 0.0, 0.15,
                         variantes=int(parametros["aumentacion"]), mensaje="Calculando espectrogramas")
        if r is None:
            return PAUSADO
        X, y, origen = r
        entreno_idx, valid_idx = entreno.dividir(datos, parametros)
        pos_entreno = entreno.indices_aumentados(origen, entreno_idx)
        pos_valid = entreno.solo_originales(origen, valid_idx)
        # Normalización con la media y desviación del entrenamiento (van en el modelo).
        media, desv = float(X[pos_entreno].mean()), float(X[pos_entreno].std() + 1e-6)
        Xn = ((X - media) / desv)[..., None]
        keras = entreno.tf().keras
        n = len(datos.clases)

        def construir():
            return keras.Sequential([
                keras.Input((audio.TRAMAS, audio.BANDAS, 1)),
                keras.layers.Conv2D(8, 3, padding="same", activation="relu"), keras.layers.MaxPooling2D(),
                keras.layers.Conv2D(16, 3, padding="same", activation="relu"), keras.layers.MaxPooling2D(),
                keras.layers.Conv2D(32, 3, padding="same", activation="relu"),
                keras.layers.GlobalAveragePooling2D(), keras.layers.Dropout(0.3),
                keras.layers.Dense(n, activation="softmax"),
            ])

        red = entreno.entrenar_keras(construir, Xn[pos_entreno], y[pos_entreno],
                                     Xn[pos_valid] if len(pos_valid) else None, y[pos_valid] if len(pos_valid) else None,
                                     parametros["epocas"], 16, parametros["tasa"], control, punto, 0.15, 0.85)
        if red is PAUSADO:
            return PAUSADO
        evaluar = pos_valid if len(pos_valid) else entreno.solo_originales(origen, entreno_idx)
        predichas = red.predict(Xn[evaluar], verbose=0).argmax(1)
        red.save(salida / "red.keras")
        metricas = entreno.resultado(y[evaluar], predichas, datos.clases, not len(valid_idx))
        control.paso(0.9, "Reduciendo el modelo a números de 8 bits para la placa")
        representativos = Xn[pos_entreno][np.random.default_rng(0).permutation(len(pos_entreno))]
        contenido = entreno.a_tflite_int8(red, representativos)
        # Entradas de la red para que ESP-DL (exportador experimental) ajuste sus enteros.
        np.savez_compressed(salida / "calibracion.npz", rasgos=representativos[:64].astype(np.float16))
        (salida / "modelo_int8.tflite").write_bytes(contenido)
        pred8 = entreno.predecir_tflite(contenido, Xn[evaluar]).argmax(1)
        metricas["exactitud_int8"] = float((pred8 == y[evaluar]).mean()) if len(evaluar) else None
        metricas["tflite_kb"] = round(len(contenido) / 1024, 1)
        entreno.guardar_json(salida, {"algoritmo": "cnn_log_mel", "clases": datos.clases, "media": media,
                                      "desviacion": desv, "tramas": audio.TRAMAS, "bandas": audio.BANDAS,
                                      "tflite": "modelo_int8.tflite"})
        return metricas

    def predecir(self, carpeta, entradas):
        return self.cargar(carpeta)(entradas)

    def cargar(self, carpeta):
        info = entreno.leer_json(carpeta)
        red = entreno.tf().keras.models.load_model(Path(carpeta) / "red.keras")

        def predecir(entradas):
            X = np.stack([audio.log_mel(leer_audio_ajustado(e)) for e in entradas])
            return red.predict(((X - info["media"]) / info["desviacion"])[..., None], verbose=0).tolist()
        return predecir

    def portable(self, carpeta):
        info = entreno.leer_json(carpeta)
        red = entreno.tf().keras.models.load_model(Path(carpeta) / "red.keras")
        rasgos = portable.rasgos_log_mel(info["media"], info["desviacion"])
        return portable.modelo("audio", info["algoritmo"], info["clases"], rasgos, {"tipo": "ninguna"},
                               red=portable.red_keras(red), tflite=portable.tflite_info(info["tflite"], rasgos))
