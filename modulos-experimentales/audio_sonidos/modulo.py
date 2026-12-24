"""Detector de sonidos para placas (experimental): YAMNet recortada + regresión logística, en 8 bits.

YAMNet tiene 14 capas; las primeras ya describen bien los sonidos y ocupan mucho menos. Se cortan en
la capa 6 (256 valores por sonido) o en la 9 (512), se hace la media de todo el segundo y encima se
entrena una regresión logística con las clases del proyecto. El resultado es una sola red (espectro de
99 × 64 → probabilidades) que se guarda en TFLite de 8 bits para las placas.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np

from entrenamodelosml import pesos
from entrenamodelosml.modulos.api import PAUSADO, Algoritmo, ErrorModulo
from entrenamodelosml.modulos.comun import audio, cache, entreno, portable
from entrenamodelosml.modulos.comun.api_audio import leer_audio_ajustado

CAPAS = {"pequeno": 6, "mediano": 9}
TRAMAS = 99                 # 1 s entero (YAMNet original: 96 tramas, 0,96 s)
REPRESENTATIVOS = 100       # ejemplos para ajustar los 8 bits
_FRENTE = None


def _espectro(x: np.ndarray) -> np.ndarray:
    """Espectro log-mel de YAMNet (99 × 64) de 1 s de sonido, igual que en los exportadores."""
    global _FRENTE
    from entrenamodelosml.exportadores.motor import motor

    if _FRENTE is None:
        import tensorflow as tf

        from entrenamodelosml.modulos.comun.yamnet import params

        p = params.Params()
        mel = tf.signal.linear_to_mel_weight_matrix(p.mel_bands, 257, p.sample_rate, p.mel_min_hz, p.mel_max_hz).numpy()
        _FRENTE = {"ventana": 400, "salto": 160, "fft": 512, "eps": p.log_offset, "parche": TRAMAS,
                   "salto_parche": 48}, mel
    r, mel = _FRENTE
    return motor.parches_yamnet(x, r, mel)[0][..., None]


def _red(capas: int, cabeza=None):
    """Red de Keras: espectro → media de la capa `capas` (y, con `cabeza`, probabilidades)."""
    from tf_keras import Input, Model, layers

    from entrenamodelosml.modulos.comun.yamnet import modelo

    entreno.tf()                                             # hilos según la cola
    entrada = x = Input((TRAMAS, 64, 1))
    for capa in modelo(pesos.ruta("yamnet")).layers:
        if capa.name.startswith("layer") and int(capa.name.split("/")[0][5:]) <= capas:
            x = capa(x)
    x = layers.GlobalAveragePooling2D()(x)
    if cabeza is None:
        return Model(entrada, x)
    final = layers.Dense(cabeza[0].shape[1], activation="softmax")
    red = Model(entrada, final(x))
    final.set_weights(list(cabeza))
    return red


class Modulo(Algoritmo):
    def entrenar(self, datos, parametros, control, salida, punto):
        from sklearn.preprocessing import StandardScaler

        capas = CAPAS[parametros["tamano"]]
        extractor = []

        def espectros(rutas, semillas):
            lote = []
            for r, s in zip(rutas, semillas):
                x = leer_audio_ajustado(r)
                lote.append(_espectro(x if s is None else audio.aumentar(x, np.random.default_rng(s))))
            return np.stack(lote)

        def calcular(rutas, semillas):
            if not extractor:
                extractor.append(_red(capas))
            return extractor[0].predict(espectros(rutas, semillas), verbose=0)

        r = cache.rasgos(datos, f"yamnet_capa{capas}_{TRAMAS}", calcular, control, 0.02, 0.6,
                         variantes=int(parametros["aumentacion"]), mensaje="Analizando ejemplos con la red base")
        if r is None:
            return PAUSADO
        X, y, origen = r
        entreno_idx, valid_idx = entreno.dividir(datos, parametros)
        pos = entreno.indices_aumentados(origen, entreno_idx)
        if len(np.unique(y[pos])) < 2:
            raise ErrorModulo("Hacen falta ejemplos de al menos dos clases para entrenar.")
        control.paso(0.65, "Entrenando la capa final")
        escala = StandardScaler().fit(X[pos])
        # Valores que casi no cambian: sin tope, su peso sería enorme y los 8 bits lo estropearían.
        desv = np.maximum(escala.scale_, 0.1 * np.median(escala.scale_))
        lr = entreno.regresion_logistica(parametros["regularizacion"], max_iter=1000)
        lr.fit((X[pos] - escala.mean_) / desv, y[pos])
        W, b = _pesos(lr, len(datos.clases))
        W = W / desv[:, None]
        b = b - escala.mean_ @ W
        W, b = W.astype(np.float32), b.astype(np.float32)
        np.savez(salida / "cabeza.npz", W=W, b=b)
        entreno.guardar_json(salida, {"algoritmo": "yamnet_recortada", "clases": datos.clases, "capas": capas,
                                      "tflite": "modelo_int8.tflite"})

        evaluar = entreno.solo_originales(origen, valid_idx if len(valid_idx) else entreno_idx)
        metricas = entreno.resultado(y[evaluar], entreno.softmax_lineal(X[evaluar], W, b).argmax(1), datos.clases,
                                     not len(valid_idx), ejemplos_entrenamiento=int(len(pos)))
        control.paso(0.75, "Reduciendo el modelo a números de 8 bits para la placa")
        elegidos = np.random.default_rng(0).permutation(entreno_idx)[:REPRESENTATIVOS]
        S = espectros([datos.ejemplos[i][0] for i in elegidos], [None] * len(elegidos))
        contenido = entreno.a_tflite_int8(_red(capas, (W, b)), S)
        (salida / "modelo_int8.tflite").write_bytes(contenido)
        np.savez_compressed(salida / "calibracion.npz", rasgos=S[:64].astype(np.float16))
        medir = [int(i) for i in (valid_idx if len(valid_idx) else entreno_idx)]
        pred8 = entreno.predecir_tflite(contenido, espectros([datos.ejemplos[i][0] for i in medir], [None] * len(medir)))
        metricas["exactitud_int8"] = float(np.mean(pred8.argmax(1) == [datos.ejemplos[i][1] for i in medir]))
        metricas["tflite_kb"] = round(len(contenido) / 1024, 1)
        return metricas

    def predecir(self, carpeta, entradas):
        return self.cargar(carpeta)(entradas)

    def cargar(self, carpeta):
        c = np.load(Path(carpeta) / "cabeza.npz")
        red = _red(entreno.leer_json(carpeta)["capas"], (c["W"], c["b"]))

        def predecir(entradas):
            return red.predict(np.stack([_espectro(leer_audio_ajustado(e)) for e in entradas]), verbose=0).tolist()
        return predecir

    def portable(self, carpeta):
        from entrenamodelosml.modulos.comun.yamnet import portable_yamnet

        info = entreno.leer_json(carpeta)
        c = np.load(Path(carpeta) / "cabeza.npz")
        rasgos, red = portable_yamnet(pesos.ruta("yamnet"), info["capas"], TRAMAS, (c["W"], c["b"]))
        return portable.modelo("audio", info["algoritmo"], info["clases"], rasgos, {"tipo": "ninguna"}, red=red,
                               tflite=portable.tflite_info(info["tflite"], rasgos))


def _pesos(lr, n_clases: int):
    """(W, b) con una columna por clase. scikit-learn guarda una sola fila con dos clases y se salta
    las clases sin ejemplos."""
    W = np.zeros((lr.coef_.shape[1], n_clases))
    b = np.full(n_clases, -20.0)
    if len(lr.classes_) == 2:
        uno = lr.classes_[1]
        W[:, uno], b[uno], b[lr.classes_[0]] = lr.coef_[0], lr.intercept_[0], 0.0
    else:
        W[:, lr.classes_], b[lr.classes_] = lr.coef_.T, lr.intercept_
    return W, b
