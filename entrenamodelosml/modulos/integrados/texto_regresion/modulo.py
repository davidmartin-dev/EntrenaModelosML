"""TF-IDF + regresión logística (forma lineal exportable)."""

from __future__ import annotations

import numpy as np

from entrenamodelosml.modulos.api import Algoritmo, ErrorModulo, leer_texto
from entrenamodelosml.modulos.comun import entreno, portable, texto


class Modulo(Algoritmo):
    def entrenar(self, datos, parametros, control, salida, punto):
        from sklearn.feature_extraction.text import TfidfVectorizer

        control.paso(0.05, "Leyendo frases")
        frases = [leer_texto(r) for r, _ in datos.ejemplos]
        y = np.array(datos.etiquetas)
        entreno_idx, valid_idx = entreno.dividir(datos, parametros)
        if len(set(y[entreno_idx])) < 2:
            raise ErrorModulo("Hacen falta ejemplos de al menos dos clases para entrenar.")
        control.paso(0.2, "Calculando la importancia de cada palabra")
        vec = TfidfVectorizer(analyzer=texto.tokenizar, max_features=parametros["max_vocabulario"])
        X = vec.fit_transform([frases[i] for i in entreno_idx])
        control.paso(0.4, "Ajustando los pesos")
        m = entreno.regresion_logistica(parametros["regularizacion"], max_iter=2000).fit(X, y[entreno_idx])
        n = len(datos.clases)
        pesos = np.full((n, X.shape[1]), 0.0)
        sesgos = np.full(n, -1e3)
        if len(m.classes_) == 2:
            fila, sesgo = m.coef_[0], m.intercept_[0]
            pesos[m.classes_[0]], pesos[m.classes_[1]] = -fila / 2, fila / 2
            sesgos[m.classes_[0]], sesgos[m.classes_[1]] = -sesgo / 2, sesgo / 2
        else:
            pesos[m.classes_], sesgos[m.classes_] = m.coef_, m.intercept_
        modelo = texto.a_lineal(vec, pesos, sesgos, idf=vec.idf_, norma_l2=True)
        control.paso(0.8, "Midiendo aciertos")
        evaluar = valid_idx if len(valid_idx) else entreno_idx
        predichas = [int(np.argmax(texto.predecir_lineal(modelo, frases[i]))) for i in evaluar]
        entreno.guardar_json(salida, {"algoritmo": "regresion_logistica", "clases": datos.clases, **modelo})
        return entreno.resultado(y[evaluar], predichas, datos.clases, not len(valid_idx),
                                 vocabulario=len(modelo["vocabulario"]))

    def predecir(self, carpeta, entradas):
        modelo = entreno.leer_json(carpeta)
        return [texto.predecir_lineal(modelo, texto.texto_de(e)) for e in entradas]

    def portable(self, carpeta):
        m = entreno.leer_json(carpeta)
        rasgos = {"tipo": "bolsa", "vocabulario": m["vocabulario"], "norma_l2": bool(m["norma_l2"]),
                  "idf": None if m["idf"] is None else portable.tabla(m["idf"])}
        return portable.modelo("texto", m["algoritmo"], m["clases"], rasgos,
                               portable.cabeza_lineal(np.asarray(m["pesos"], np.float32).T, m["sesgos"]))
