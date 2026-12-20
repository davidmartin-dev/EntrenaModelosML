"""Clasificadores de texto clásicos exportados a C++ (Arduino/ESP32) y JavaScript.

Algoritmos: bolsa de palabras + Naive Bayes multinomial, y TF-IDF + regresión
logística. Los dos se reducen a la misma forma lineal, así que el código
generado es uno solo:

    puntuación[c] = sesgo[c] + suma_w valor(w) * peso[c][w]
    probabilidades = softmax(puntuación)

con valor(w) = número de apariciones (NB) o TF-IDF normalizado L2 (RL).

El tokenizador es parte de la especificación y se implementa igual en los tres
lenguajes: minúsculas, vocales acentuadas y ñ a su letra base, y cualquier otro
carácter que no sea letra o cifra ASCII separa palabras.
"""

from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
from sklearn.feature_extraction.text import CountVectorizer, TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.naive_bayes import MultinomialNB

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


def entrenar(frases: list[str], etiquetas: list[int], algoritmo: str, max_vocab: int = 1000) -> dict:
    if algoritmo == "naive_bayes":
        vec = CountVectorizer(analyzer=tokenizar, max_features=max_vocab)
        X = vec.fit_transform(frases)
        m = MultinomialNB(alpha=1.0).fit(X, etiquetas)
        pesos, sesgos, idf, norma = m.feature_log_prob_, m.class_log_prior_, None, False
    elif algoritmo == "regresion_logistica":
        vec = TfidfVectorizer(analyzer=tokenizar, max_features=max_vocab)
        X = vec.fit_transform(frases)
        m = LogisticRegression(max_iter=2000, alpha=0.1).fit(X, etiquetas)
        pesos, sesgos, idf, norma = m.coef_, m.intercept_, vec.idf_, True
        if pesos.shape[0] == 1:  # dos clases: sklearn guarda una sola fila
            pesos = np.vstack([-pesos[0] / 2, pesos[0] / 2])
            sesgos = np.array([-sesgos[0] / 2, sesgos[0] / 2])
    else:
        raise ValueError(algoritmo)
    vocab = sorted(vec.vocabulary_, key=vec.vocabulary_.get)
    orden = np.argsort(vocab)  # vocabulario ordenado para búsqueda binaria
    return {
        "algoritmo": algoritmo,
        "vocabulario": [vocab[i] for i in orden],
        "pesos": pesos[:, orden].astype(np.float32).tolist(),
        "sesgos": np.asarray(sesgos, dtype=np.float32).tolist(),
        "idf": None if idf is None else np.asarray(idf, dtype=np.float32)[orden].tolist(),
        "norma_l2": norma,
        "_sklearn": (vec, m),
    }


def predecir(modelo: dict, texto: str) -> np.ndarray:
    """Implementación de referencia de la forma lineal (sin sklearn)."""
    indice = {w: i for i, w in enumerate(modelo["vocabulario"])}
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
    return p / p.sum()


def a_json(modelo: dict, clases: list[str]) -> str:
    return json.dumps({k: v for k, v in modelo.items() if not k.startswith("_")} | {"clases": clases},
                      ensure_ascii=False)


def a_cabecera_c(modelo: dict, clases: list[str]) -> str:
    """Genera modelo_texto.h. Las tablas van en flash (const / PROGMEM en AVR)."""
    nc, nv = len(clases), len(modelo["vocabulario"])
    palabras = "".join(w + "\\0" for w in modelo["vocabulario"])
    desplaz, pos = [], 0
    for w in modelo["vocabulario"]:
        desplaz.append(pos)
        pos += len(w) + 1
    flt = lambda xs: ",".join(f"{float(x)!r}f" for x in xs)  # noqa: E731
    lineas = [
        "// Generado por EntrenaModelosML. No editar.",
        "#pragma once",
        f"#define TXT_CLASES {nc}",
        f"#define TXT_VOCAB {nv}",
        f"#define TXT_USA_IDF {0 if modelo['idf'] is None else 1}",
        f"#define TXT_NORMA_L2 {1 if modelo['norma_l2'] else 0}",
        "static const char* const TXT_NOMBRES[TXT_CLASES] = {" + ",".join(json.dumps(c, ensure_ascii=False) for c in clases) + "};",
        f'static const char TXT_PALABRAS[] = "{palabras}";',
        "static const unsigned short TXT_DESPLAZ[TXT_VOCAB] = {" + ",".join(map(str, desplaz)) + "};",
        "static const float TXT_SESGOS[TXT_CLASES] = {" + flt(modelo["sesgos"]) + "};",
        "static const float TXT_PESOS[TXT_CLASES][TXT_VOCAB] = {" + ",".join("{" + flt(f) + "}" for f in modelo["pesos"]) + "};",
    ]
    if modelo["idf"] is not None:
        lineas.append("static const float TXT_IDF[TXT_VOCAB] = {" + flt(modelo["idf"]) + "};")
    return "\n".join(lineas) + "\n"
