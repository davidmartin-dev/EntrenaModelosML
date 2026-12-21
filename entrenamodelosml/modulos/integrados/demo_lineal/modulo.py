"""Clasificador lineal (regresión logística multiclase) entrenado por descenso de gradiente.

Rasgos:
- texto: bolsa de palabras y pares de palabras con «hashing» (512 dimensiones).
- imagen: miniatura en color de 12×12 píxeles más un histograma de color (448 dimensiones).
- audio: energía logarítmica en 24 bandas de frecuencia en 4 tramos del segundo (96 dimensiones).
"""

from __future__ import annotations

import json
import re
import time
import unicodedata
import zlib
from pathlib import Path

import numpy as np

from entrenamodelosml.modulos.api import (Algoritmo, ErrorModulo, leer_audio, leer_imagen, leer_texto,
                                          metricas)

DIM_TEXTO = 512


def _palabras(texto: str) -> list[str]:
    t = unicodedata.normalize("NFKD", texto.lower())
    t = "".join(c for c in t if not unicodedata.combining(c))
    return re.findall(r"[a-z0-9ñ]+", t)


def rasgos_texto(texto: str) -> np.ndarray:
    v = np.zeros(DIM_TEXTO, dtype=np.float32)
    p = _palabras(texto)
    for token in p + [a + "_" + b for a, b in zip(p, p[1:])]:
        v[zlib.crc32(token.encode()) % DIM_TEXTO] += 1
    n = np.linalg.norm(v)
    return v / n if n else v


def rasgos_imagen(ruta) -> np.ndarray:
    a = leer_imagen(ruta, lado=12)
    histograma = [np.histogram(a[..., c], bins=8, range=(0, 1))[0] / a[..., c].size for c in range(3)]
    return np.concatenate([a.ravel(), *histograma]).astype(np.float32)


def rasgos_audio(ruta) -> np.ndarray:
    x = leer_audio(ruta)[:16000]
    x = np.pad(x, (0, 16000 - len(x)))
    bandas = np.geomspace(60, 8000, 25)
    salida = []
    for tramo in np.split(x, 4):
        espectro = np.abs(np.fft.rfft(tramo * np.hanning(len(tramo)))) ** 2
        f = np.fft.rfftfreq(len(tramo), 1 / 16000)
        salida += [np.log(espectro[(f >= a) & (f < b)].sum() + 1e-6) for a, b in zip(bandas, bandas[1:])]
    return np.array(salida, dtype=np.float32)


def rasgos(tipo: str, entrada) -> np.ndarray:
    if tipo == "texto":
        texto = entrada if isinstance(entrada, str) and not Path(str(entrada)).is_file() else leer_texto(entrada)
        return rasgos_texto(texto)
    return rasgos_imagen(entrada) if tipo == "imagen" else rasgos_audio(entrada)


def softmax(z: np.ndarray) -> np.ndarray:
    z = z - z.max(axis=1, keepdims=True)
    e = np.exp(z)
    return e / e.sum(axis=1, keepdims=True)


class Modulo(Algoritmo):
    def entrenar(self, datos, parametros, control, salida, punto):
        estado = Path(punto) / "estado.npz"
        if estado.exists():  # reanudar tras una pausa
            e = np.load(estado)
            X, y, entreno, validacion = e["X"], e["y"], e["entreno"], e["validacion"]
            W, b, mu, sd = e["W"], e["b"], e["mu"], e["sd"]
            primera = int(e["epoca"])
        else:
            if len(datos.clases) < 2:
                raise ErrorModulo("Hacen falta al menos dos clases con ejemplos.")
            total = len(datos.ejemplos)
            filas = []
            for i, (ruta, _) in enumerate(datos.ejemplos):
                filas.append(rasgos(datos.tipo, ruta))
                if i % 20 == 0:
                    control.paso(0.2 * i / total, f"Leyendo ejemplos: {i} de {total}")
            X = np.stack(filas)
            y = np.array(datos.etiquetas)
            entreno, validacion = datos.dividir(int(parametros["validacion"]) / 100)
            entreno, validacion = np.array(entreno, dtype=int), np.array(validacion, dtype=int)
            mu, sd = X[entreno].mean(axis=0), X[entreno].std(axis=0) + 1e-6
            W = np.zeros((X.shape[1], len(datos.clases)), dtype=np.float32)
            b = np.zeros(len(datos.clases), dtype=np.float32)
            primera = 0

        epocas, tasa = parametros["epocas"], parametros["tasa"]
        Xn = (X - mu) / sd
        Y = np.eye(len(datos.clases), dtype=np.float32)[y]
        Xe, Ye = Xn[entreno], Y[entreno]
        for epoca in range(primera, epocas):
            P = softmax(Xe @ W + b)
            G = (P - Ye) / len(Xe)
            W -= tasa * (Xe.T @ G + 1e-3 * W)
            b -= tasa * G.sum(axis=0)
            perdida = float(-np.mean(np.sum(Ye * np.log(P + 1e-9), axis=1)))
            acierto = float(np.mean(P.argmax(axis=1) == y[entreno]))
            if parametros["espera_ms"]:
                time.sleep(parametros["espera_ms"] / 1000)
            orden = control.paso(0.2 + 0.8 * (epoca + 1) / epocas,
                                 f"Época {epoca + 1} de {epocas}: acierto {acierto:.0%}, pérdida {perdida:.3f}")
            if orden == "pausar" and epoca + 1 < epocas:
                Path(punto).mkdir(parents=True, exist_ok=True)
                np.savez(estado, X=X, y=y, entreno=entreno, validacion=validacion, W=W, b=b, mu=mu, sd=sd,
                         epoca=epoca + 1)
                return control.pausado()

        evaluar = validacion if len(validacion) else entreno
        predichas = softmax(Xn[evaluar] @ W + b).argmax(axis=1)
        resultado = metricas(y[evaluar].tolist(), predichas.tolist(), datos.clases)
        resultado["sin_validacion"] = not len(validacion)
        resultado["acierto_entrenamiento"] = float(np.mean(softmax(Xe @ W + b).argmax(axis=1) == y[entreno]))
        salida = Path(salida)
        np.savez(salida / "modelo.npz", W=W, b=b, mu=mu, sd=sd)
        (salida / "modelo.json").write_text(json.dumps({"tipo": datos.tipo, "clases": datos.clases,
                                                         "dimensiones": int(X.shape[1])}, ensure_ascii=False))
        return resultado

    def predecir(self, carpeta, entradas):
        carpeta = Path(carpeta)
        info = json.loads((carpeta / "modelo.json").read_text(encoding="utf-8"))
        m = np.load(carpeta / "modelo.npz")
        X = np.stack([rasgos(info["tipo"], e) for e in entradas])
        return softmax(((X - m["mu"]) / m["sd"]) @ m["W"] + m["b"]).tolist()
