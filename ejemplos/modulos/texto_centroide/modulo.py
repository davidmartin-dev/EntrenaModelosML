"""Frase media (centroide): un clasificador de textos mínimo, como ejemplo de módulo instalable.

Cada clase se resume en su «frase media»: cuántas veces sale, de media, cada palabra en sus
frases. Una frase nueva se asigna a la clase cuya frase media se le parece más (similitud del
coseno). Solo necesita numpy y las utilidades comunes de la plataforma.
"""

from __future__ import annotations

import numpy as np

from entrenamodelosml.modulos.api import Algoritmo, leer_texto
from entrenamodelosml.modulos.comun import entreno, portable, texto

TEMPERATURA = 10.0  # convierte las similitudes (0 a 1) en probabilidades más marcadas


def _vector(frase: str, vocabulario: dict[str, int]) -> np.ndarray:
    v = np.zeros(len(vocabulario), dtype=np.float32)
    for palabra in texto.tokenizar(frase):
        i = vocabulario.get(palabra)
        if i is not None:
            v[i] += 1
    n = np.linalg.norm(v)
    return v / n if n else v


def _probabilidades(centroides: np.ndarray, v: np.ndarray) -> list[float]:
    s = centroides @ v * TEMPERATURA
    e = np.exp(s - s.max())
    return (e / e.sum()).tolist()


class Modulo(Algoritmo):
    def entrenar(self, datos, parametros, control, salida, punto):
        control.paso(0.1, "Leyendo frases")
        frases = [leer_texto(r) for r, _ in datos.ejemplos]
        y = np.asarray(datos.etiquetas)
        entreno_idx, valid_idx = entreno.dividir(datos, parametros)
        vocabulario = {w: i for i, w in enumerate(texto.crear_vocabulario([frases[i] for i in entreno_idx], 5002))}
        control.paso(0.4, "Calculando la frase media de cada clase")
        centroides = np.zeros((len(datos.clases), len(vocabulario)), dtype=np.float32)
        for i in entreno_idx:
            centroides[y[i]] += _vector(frases[i], vocabulario)
        normas = np.linalg.norm(centroides, axis=1, keepdims=True)
        centroides = np.divide(centroides, normas, out=np.zeros_like(centroides), where=normas > 0)
        control.paso(0.8, "Midiendo aciertos")
        evaluar = valid_idx if len(valid_idx) else entreno_idx
        predichas = [int(np.argmax(_probabilidades(centroides, _vector(frases[i], vocabulario)))) for i in evaluar]
        entreno.guardar_json(salida, {"clases": datos.clases, "vocabulario": vocabulario,
                                      "centroides": centroides.round(5).tolist()})
        return entreno.resultado([y[i] for i in evaluar], predichas, datos.clases, not len(valid_idx),
                                 vocabulario=len(vocabulario))

    def predecir(self, carpeta, entradas):
        m = entreno.leer_json(carpeta)
        centroides = np.asarray(m["centroides"], dtype=np.float32)
        return [_probabilidades(centroides, _vector(texto.texto_de(e), m["vocabulario"])) for e in entradas]

    def portable(self, carpeta):
        """Formato común de los exportadores: es una «bolsa de palabras» normalizada (norma L2)
        seguida de una capa lineal (centroides × temperatura, sin sesgo) y softmax."""
        m = entreno.leer_json(carpeta)
        vocabulario = sorted(m["vocabulario"], key=m["vocabulario"].get)
        centroides = np.asarray(m["centroides"], dtype=np.float32)
        rasgos = {"tipo": "bolsa", "vocabulario": vocabulario, "norma_l2": True, "idf": None}
        cabeza = portable.cabeza_lineal(centroides.T * TEMPERATURA, np.zeros(len(m["clases"]), np.float32))
        return portable.modelo("texto", "centroide", m["clases"], rasgos, cabeza)
