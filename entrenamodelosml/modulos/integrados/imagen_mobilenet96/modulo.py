"""MobileNetV2 0,35 a 96 px + capa final, cuantizada a int8 para ESP32-S3/P4 (TFLite Micro)."""

from __future__ import annotations

from pathlib import Path

import numpy as np

from entrenamodelosml.modulos.api import PAUSADO, Algoritmo
from entrenamodelosml.modulos.comun import bases, entreno, imagen, portable, transferencia

LADO = 96


def red_completa(W, b):
    """Imagen 96×96×3 (0..255) → probabilidades: lo que se ejecutará en la placa."""
    keras = entreno.tf().keras
    entrada = keras.Input((LADO, LADO, 3))
    x = keras.layers.Rescaling(1 / 127.5, offset=-1.0)(entrada)
    x = bases.mobilenet(LADO)(x)
    capa = keras.layers.Dense(W.shape[1], activation="softmax")
    salida = capa(x)
    capa.set_weights([W, b])
    return keras.Model(entrada, salida)


class Modulo(Algoritmo):
    def entrenar(self, datos, parametros, control, salida, punto):
        r = transferencia.entrenar(datos, parametros, control, salida, punto,
                                   bases.nombre_cache_mobilenet(LADO), bases.calculador_mobilenet(LADO), fin=0.8)
        if r is PAUSADO:
            return PAUSADO
        metricas, info = r
        control.paso(0.82, "Reduciendo el modelo a números de 8 bits para la placa")
        red = red_completa(info["W"], info["b"])
        muestras = info["entreno_idx"][np.random.default_rng(0).permutation(len(info["entreno_idx"]))[:100]]
        representativas = np.stack([imagen.abrir(datos.ejemplos[i][0], LADO) for i in muestras])
        contenido = entreno.a_tflite_int8(red, representativas)
        (salida / "modelo_int8.tflite").write_bytes(contenido)
        # Imágenes de calibración (píxeles de 0 a 255) para otros cuantizadores, como el de ESP-DL.
        np.savez_compressed(salida / "calibracion.npz", pixeles=np.asarray(representativas[:64]).round().astype(np.uint8))
        control.paso(0.95, "Midiendo los aciertos del modelo de 8 bits")
        evaluar = info["valid_idx"] if len(info["valid_idx"]) else info["entreno_idx"]
        X = np.stack([imagen.abrir(datos.ejemplos[i][0], LADO) for i in evaluar])
        pred = entreno.predecir_tflite(contenido, X).argmax(1)
        reales = np.array(datos.etiquetas)[evaluar]
        metricas["exactitud_int8"] = float((pred == reales).mean()) if len(reales) else None
        metricas["tflite_kb"] = round(len(contenido) / 1024, 1)
        entreno.guardar_json(salida, {"algoritmo": "mobilenet_v2_0.35", "lado": LADO, "clases": datos.clases,
                                      "base": "mobilenet_v2_0.35_96", "tflite": "modelo_int8.tflite"})
        return metricas

    def predecir(self, carpeta, entradas):
        c = np.load(Path(carpeta) / "cabeza.npz")
        lote = np.stack([imagen.abrir(e, LADO) for e in entradas])
        E = bases.mobilenet(LADO).predict(bases.preparar_mobilenet(lote), verbose=0)
        return entreno.softmax_lineal(E, c["W"], c["b"]).tolist()

    def portable(self, carpeta):
        info = entreno.leer_json(carpeta)
        c = np.load(Path(carpeta) / "cabeza.npz")
        return portable.modelo("imagen", info["algoritmo"], info["clases"],
                               portable.rasgos_imagen(LADO, False, 1 / 127.5, -1.0), {"tipo": "ninguna"},
                               red=portable.red_cabeza(bases.mobilenet(LADO), c["W"], c["b"]),
                               tflite=portable.tflite_info(info["tflite"], portable.rasgos_imagen(LADO, False, 1, 0)))
