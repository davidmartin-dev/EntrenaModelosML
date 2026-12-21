"""Transferencia de aprendizaje con MobileNetV2 0,35 a 224 px (red base de Teachable Machine)."""

from __future__ import annotations

from pathlib import Path

import numpy as np

from entrenamodelosml.modulos.api import PAUSADO, Algoritmo
from entrenamodelosml.modulos.comun import bases, entreno, imagen, portable, transferencia

LADO = 224


class Modulo(Algoritmo):
    def entrenar(self, datos, parametros, control, salida, punto):
        r = transferencia.entrenar(datos, parametros, control, salida, punto,
                                   bases.nombre_cache_mobilenet(LADO), bases.calculador_mobilenet(LADO))
        if r is PAUSADO:
            return PAUSADO
        metricas, _ = r
        entreno.guardar_json(salida, {"algoritmo": "mobilenet_v2_0.35", "lado": LADO, "clases": datos.clases,
                                      "base": "mobilenet_v2_0.35_224"})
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
                               red=portable.red_cabeza(bases.mobilenet(LADO), c["W"], c["b"]))
