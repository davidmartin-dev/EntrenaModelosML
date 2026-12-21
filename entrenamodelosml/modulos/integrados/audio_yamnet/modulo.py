"""Transferencia de aprendizaje con YAMNet: embeddings de 1024 valores en caché + capa final."""

from __future__ import annotations

from pathlib import Path

import numpy as np

from entrenamodelosml import pesos
from entrenamodelosml.modulos.api import PAUSADO, Algoritmo
from entrenamodelosml.modulos.comun import bases, entreno, portable, transferencia
from entrenamodelosml.modulos.comun.api_audio import leer_audio_ajustado


class Modulo(Algoritmo):
    def entrenar(self, datos, parametros, control, salida, punto):
        r = transferencia.entrenar(datos, parametros, control, salida, punto, "yamnet", bases.calculador_yamnet())
        if r is PAUSADO:
            return PAUSADO
        metricas, _ = r
        entreno.guardar_json(salida, {"algoritmo": "yamnet", "clases": datos.clases, "base": "yamnet"})
        return metricas

    def predecir(self, carpeta, entradas):
        from entrenamodelosml.modulos.comun.yamnet import embedding

        c = np.load(Path(carpeta) / "cabeza.npz")
        ruta = pesos.ruta("yamnet")
        E = np.stack([embedding(ruta, leer_audio_ajustado(e)) for e in entradas])
        return entreno.softmax_lineal(E, c["W"], c["b"]).tolist()

    def portable(self, carpeta):
        from entrenamodelosml.modulos.comun.yamnet import portable_yamnet

        info = entreno.leer_json(carpeta)
        c = np.load(Path(carpeta) / "cabeza.npz")
        rasgos, red = portable_yamnet(pesos.ruta("yamnet"))
        return portable.modelo("audio", info["algoritmo"], info["clases"], rasgos,
                               portable.cabeza_lineal(c["W"], c["b"]), red=red)
