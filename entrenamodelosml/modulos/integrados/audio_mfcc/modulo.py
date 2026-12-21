"""MFCC resumidos (78 valores) + bosque aleatorio o SVM de scikit-learn."""

from __future__ import annotations

import pickle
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
        salida.append(audio.rasgos_mfcc(x))
    return np.stack(salida)


class Modulo(Algoritmo):
    def entrenar(self, datos, parametros, control, salida, punto):
        from sklearn.ensemble import RandomForestClassifier
        from sklearn.pipeline import make_pipeline
        from sklearn.preprocessing import StandardScaler
        from sklearn.svm import SVC

        r = cache.rasgos(datos, "mfcc_65", calcular, control, 0.0, 0.6,
                         variantes=int(parametros["aumentacion"]), mensaje="Calculando la huella de cada sonido")
        if r is None:
            return PAUSADO
        X, y, origen = r
        entreno_idx, valid_idx = entreno.dividir(datos, parametros)
        pos_entreno = entreno.indices_aumentados(origen, entreno_idx)
        pos_valid = entreno.solo_originales(origen, valid_idx)
        control.paso(0.7, "Entrenando el clasificador")
        if parametros["clasificador"] == "svm":
            clasificador = make_pipeline(StandardScaler(), SVC(probability=True, random_state=1))
        else:
            clasificador = RandomForestClassifier(n_estimators=parametros["arboles"],
                                                  max_depth=parametros["profundidad"], random_state=1, n_jobs=1)
        clasificador.fit(X[pos_entreno], y[pos_entreno])
        evaluar = pos_valid if len(pos_valid) else entreno.solo_originales(origen, entreno_idx)
        predichas = clasificador.predict(X[evaluar])
        with open(salida / "clasificador.pkl", "wb") as f:
            pickle.dump(clasificador, f)
        entreno.guardar_json(salida, {"algoritmo": f"mfcc_{parametros['clasificador']}", "clases": datos.clases,
                                      "clases_vistas": [int(c) for c in clasificador.classes_]})
        return entreno.resultado(y[evaluar], predichas, datos.clases, not len(valid_idx))

    def predecir(self, carpeta, entradas):
        info = entreno.leer_json(carpeta)
        with open(Path(carpeta) / "clasificador.pkl", "rb") as f:
            clasificador = pickle.load(f)  # noqa: S301 - archivo generado por la propia plataforma
        X = np.stack([audio.rasgos_mfcc(leer_audio_ajustado(e)) for e in entradas])
        parcial = clasificador.predict_proba(X)
        prob = np.zeros((len(entradas), len(info["clases"])))
        prob[:, info["clases_vistas"]] = parcial
        return prob.tolist()

    def portable(self, carpeta):
        info = entreno.leer_json(carpeta)
        with open(Path(carpeta) / "clasificador.pkl", "rb") as f:
            clasificador = pickle.load(f)  # noqa: S301 - archivo generado por la propia plataforma
        if info["algoritmo"] == "mfcc_svm":
            cabeza = portable.cabeza_svm(clasificador, info["clases_vistas"])
        else:
            cabeza = portable.cabeza_bosque(clasificador, info["clases_vistas"])
        return portable.modelo("audio", info["algoritmo"], info["clases"], portable.rasgos_mfcc(), cabeza)
