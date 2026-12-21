"""Bolsa de palabras + Naive Bayes multinomial (forma lineal exportable)."""

from __future__ import annotations

import numpy as np

from entrenamodelosml.modulos.api import Algoritmo, leer_texto
from entrenamodelosml.modulos.comun import entreno, portable, texto


class Modulo(Algoritmo):
    def entrenar(self, datos, parametros, control, salida, punto):
        from sklearn.feature_extraction.text import CountVectorizer
        from sklearn.naive_bayes import MultinomialNB

        control.paso(0.05, "Leyendo frases")
        frases = [leer_texto(r) for r, _ in datos.ejemplos]
        y = datos.etiquetas
        entreno_idx, valid_idx = entreno.dividir(datos, parametros)
        control.paso(0.3, "Contando palabras")
        vec = CountVectorizer(analyzer=texto.tokenizar, max_features=parametros["max_vocabulario"])
        X = vec.fit_transform([frases[i] for i in entreno_idx])
        m = MultinomialNB(alpha=parametros["suavizado"]).fit(X, [y[i] for i in entreno_idx])
        # Si alguna clase no tiene ejemplos de entrenamiento, sklearn no la conoce: se completa.
        modelo = texto.a_lineal(vec, _por_clase(m.feature_log_prob_, m.classes_, len(datos.clases), -1e3),
                                _por_clase(m.class_log_prior_[:, None], m.classes_, len(datos.clases), -1e3)[:, 0])
        control.paso(0.8, "Midiendo aciertos")
        evaluar = valid_idx if len(valid_idx) else entreno_idx
        predichas = [max(range(len(datos.clases)), key=lambda c, p=texto.predecir_lineal(modelo, frases[i]): p[c])
                     for i in evaluar]
        entreno.guardar_json(salida, {"algoritmo": "naive_bayes", "clases": datos.clases, **modelo})
        return entreno.resultado([y[i] for i in evaluar], predichas, datos.clases, not len(valid_idx),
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

def _por_clase(matriz, clases_vistas, n, relleno):
    import numpy as np

    salida = np.full((n, matriz.shape[1]), relleno, dtype=np.float64)
    salida[np.asarray(clases_vistas, dtype=int)] = matriz
    return salida

