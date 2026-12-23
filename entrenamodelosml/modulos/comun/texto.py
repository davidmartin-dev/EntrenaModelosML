"""Rasgos de texto: tokenizador común y clasificadores lineales (bolsa de palabras y TF-IDF).

El tokenizador es parte de la especificación (fase 0, texto_clasico): minúsculas, vocales
acentuadas, ü, ñ y ç a su letra base, y cualquier otro carácter que no sea letra o cifra
ASCII separa palabras.
"""

from __future__ import annotations

import math

import numpy as np

MAPA = str.maketrans("áàäâéèëêíìïîóòöôúùüûñç", "aaaaeeeeiiiioooouuuunc")


def tokenizar(texto: str) -> list[str]:
    texto = texto.lower().translate(MAPA)
    tokens, actual = [], []
    for ch in texto:
        if ch.isascii() and ch.isalnum():
            actual.append(ch)
        elif actual:
            tokens.append("".join(actual))
            actual = []
    if actual:
        tokens.append("".join(actual))
    return tokens


def a_lineal(vectorizador, pesos, sesgos, idf=None, norma_l2=False) -> dict:
    """Forma lineal común (prototipo de la fase 0, rama `fase0-pruebas-concepto`): vocabulario ordenado, pesos por clase y sesgos."""
    vocab = sorted(vectorizador.vocabulary_, key=vectorizador.vocabulary_.get)
    pesos, sesgos = np.asarray(pesos, dtype=np.float64), np.asarray(sesgos, dtype=np.float64)
    if pesos.shape[0] == 1:  # dos clases en sklearn (regresión logística): una sola fila
        pesos = np.vstack([-pesos[0] / 2, pesos[0] / 2])
        sesgos = np.array([-sesgos[0] / 2, sesgos[0] / 2])
    orden = np.argsort(vocab)
    return {"vocabulario": [vocab[i] for i in orden],
            "pesos": pesos[:, orden].astype(np.float32).tolist(),
            "sesgos": sesgos.astype(np.float32).tolist(),
            "idf": None if idf is None else np.asarray(idf, dtype=np.float32)[orden].tolist(),
            "norma_l2": bool(norma_l2)}


def predecir_lineal(modelo: dict, texto: str) -> list[float]:
    """Implementación de referencia de la forma lineal (la misma que se exportará)."""
    indice = modelo.get("_indice")
    if indice is None:
        indice = modelo["_indice"] = {w: i for i, w in enumerate(modelo["vocabulario"])}
    cuenta: dict[int, float] = {}
    for t in tokenizar(texto):
        if t in indice:
            cuenta[indice[t]] = cuenta.get(indice[t], 0) + 1
    if modelo["idf"] is not None:
        cuenta = {i: c * modelo["idf"][i] for i, c in cuenta.items()}
    if modelo["norma_l2"] and cuenta:
        n = math.sqrt(sum(v * v for v in cuenta.values()))
        cuenta = {i: v / n for i, v in cuenta.items()}
    p = np.array([b + sum(v * fila[i] for i, v in cuenta.items())
                  for b, fila in zip(modelo["sesgos"], modelo["pesos"])], dtype=np.float64)
    p = np.exp(p - p.max())
    return (p / p.sum()).tolist()


def secuencias(frases: list[str], vocabulario: dict[str, int], largo: int) -> np.ndarray:
    """Índices de palabra (0 = relleno, 1 = desconocida) para la red de texto."""
    X = np.zeros((len(frases), largo), dtype=np.int32)
    for i, f in enumerate(frases):
        ids = [vocabulario.get(t, 1) for t in tokenizar(f)][:largo]
        X[i, :len(ids)] = ids
    return X


def crear_vocabulario(frases: list[str], maximo: int) -> dict[str, int]:
    from collections import Counter

    cuenta = Counter(t for f in frases for t in tokenizar(f))
    return {w: i + 2 for i, (w, _) in enumerate(cuenta.most_common(maximo - 2))}


def texto_de(entrada) -> str:
    """Las entradas de predecir() son rutas (Path) de archivos de texto o el texto mismo (str)."""
    from pathlib import Path

    return Path(entrada).read_text(encoding="utf-8") if isinstance(entrada, Path) else str(entrada)
