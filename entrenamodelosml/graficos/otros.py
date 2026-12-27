"""Dibujos de los modelos de texto, sonido e imagen.

Del modelo entero: las palabras que más empujan hacia cada clase y el sonido medio de cada clase.

De una entrada: qué parte decide. Se quita una palabra, se silencia un momento o se tapa un trozo de la foto,
se vuelve a preguntar al modelo y se mide cuánto baja la seguridad de la clase que había elegido. Sirve igual
para cualquier algoritmo, porque solo usa sus respuestas. `predecir` recibe una lista de entradas y devuelve
las probabilidades de cada una.
"""

from __future__ import annotations

import math
from collections.abc import Callable

import numpy as np
from PIL import Image, ImageOps

from ..exportadores.motor.motor import log_mel
from . import Textos
from .lienzo import LINEA, TINTA, caja, color, indice, marca, svg, texto, trazo

PALABRAS_POR_CLASE = 8
MAX_PANELES = 8
MAX_PALABRAS = 24
MOMENTOS = 10
CASILLAS = 7
LADO_FOTO = 420
FS = 16000
# Los mismos rasgos que usan los modelos de sonido de la plataforma (audio.py).
LOG_MEL = {"ventana": 480, "salto": 320, "fft": 512, "bandas": 40, "fmin": 20.0, "fmax": 7600.0, "eps": 1e-6}
# Un solo tono, de claro a oscuro, para las intensidades. En el tema oscuro se invierte con las clases g-i*.
INTENSIDADES = ["#f1f6fd", "#d5e5fa", "#b0cef5", "#86b3ef", "#5a96e7", "#3578cf", "#2159a3", "#143b70"]

Predecir = Callable[[list], list[list[float]]]


# --- El modelo entero -------------------------------------------------------------------------

def palabras_de_clases(motor) -> list[list[tuple[str, float]]] | None:
    """Las palabras con más peso de cada clase frente a las demás, o None si el modelo no pesa palabras sueltas."""
    c, r = motor.cabeza, motor.rasgos
    if r["tipo"] != "bolsa" or c["tipo"] != "lineal" or motor.red is not None:
        return None
    w = c["w"].astype(np.float64)
    if r.get("_idf") is not None:
        w = w * r["_idf"].astype(np.float64)[:, None]
    n = w.shape[1]
    ventaja = (w - (w.sum(1, keepdims=True) - w) / max(n - 1, 1)) if n > 1 else w
    salida = []
    for k in range(n):
        orden = np.argsort(-ventaja[:, k], kind="stable")[:PALABRAS_POR_CLASE]
        salida.append([(r["vocabulario"][i], float(ventaja[i, k])) for i in orden if ventaja[i, k] > 1e-6])
    return salida


def _rejilla(n: int, ancho: float, alto: float, columnas: int = 2) -> tuple[list[tuple[float, float]], float, float]:
    columnas = min(columnas, n) or 1
    pos = [(16 + (i % columnas) * (ancho + 24), 16 + (i // columnas) * (alto + 20)) for i in range(n)]
    return pos, 8 + columnas * (ancho + 24), 16 + math.ceil(n / columnas) * (alto + 20)


def palabras(motor, t: Textos) -> str:
    listas = palabras_de_clases(motor) or []
    visibles = min(len(listas), MAX_PANELES)
    tope = max((v for lista in listas for _, v in lista), default=1.0)
    pos, ancho, alto = _rejilla(visibles, 340, 44 + PALABRAS_POR_CLASE * 24)
    piezas = []
    for k in range(visibles):
        x, y = pos[k]
        piezas += [marca(k, x + 8, y + 15, 7), texto(x + 24, y + 21, motor.clases[k], 16, "start", True, maximo=32)]
        if not listas[k]:
            piezas.append(texto(x, y + 52, t("palabras_ninguna"), 13, "start", suave=True))
        for j, (palabra, v) in enumerate(listas[k]):
            fila = y + 38 + j * 24
            piezas += [texto(x + 118, fila + 14, palabra, 13.5, "end", maximo=16),
                       _barra(x + 126, fila + 3, 210 * v / tope, 14, k, f"{palabra}: {t.numero(v, 3)}")]
    if visibles < len(listas):
        piezas.append(texto(16, alto + 8, t("red_parte", n=visibles, total=len(listas)), 12, "start", suave=True))
        alto += 20
    return svg(ancho, alto, piezas, t("palabras_titulo"), t("palabras_descripcion"))


def _barra(x: float, y: float, largo: float, alto: float, clase: int, titulo: str) -> str:
    """Barra horizontal con el extremo redondeado y la base recta. Con largo negativo crece hacia la izquierda."""
    from html import escape

    signo, l = (1 if largo >= 0 else -1), max(abs(largo), 1.5)
    r = min(4, l)
    d = (f"M{x:.1f} {y:.1f}h{signo * (l - r):.1f}q{signo * r:.1f} 0 {signo * r:.1f} {r:.1f}v{alto - 2 * r:.1f}"
         f"q0 {r:.1f} {-signo * r:.1f} {r:.1f}h{-signo * (l - r):.1f}z")
    return f'<path class="g-c{indice(clase)}" d="{d}" fill="{color(clase)}"><title>{escape(titulo)}</title></path>'


def media_sonidos(sonidos: list[np.ndarray]) -> np.ndarray | None:
    if not sonidos:
        return None
    return np.mean([log_mel(x, LOG_MEL) for x in sonidos], axis=0)


def _espectrograma(L: np.ndarray, x: float, y: float, w: float, h: float, menor: float, mayor: float) -> list[str]:
    """Casillas de un log-mel (tiempo × bandas) en ocho tonos, un trazado por tono."""
    filas, columnas = L.shape[1], L.shape[0]
    nivel = np.clip(((L - menor) / ((mayor - menor) or 1) * len(INTENSIDADES)).astype(int), 0, len(INTENSIDADES) - 1)
    piezas = []
    for q, tono in enumerate(INTENSIDADES):
        d = []
        for b in range(filas):
            borde = np.flatnonzero(np.diff(np.concatenate([[0], (nivel[:, b] == q).astype(int), [0]])))
            for a, z in zip(borde[::2], borde[1::2]):
                largo = (z - a) * w / columnas
                d.append(f"M{x + a * w / columnas:.1f} {y + h - (b + 1) * h / filas:.1f}h{largo:.1f}v{h / filas + 0.3:.1f}h{-largo:.1f}z")
        if d:
            piezas.append(f'<path class="g-i{q}" d="{"".join(d)}" fill="{tono}" shape-rendering="crispEdges"/>')
    piezas.append(f'<rect class="g-marco" x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="none" stroke="{LINEA}"/>')
    return piezas


def _ejes_sonido(x: float, y: float, w: float, h: float, t: Textos) -> list[str]:
    return [texto(x - 6, y + 11, t("agudo"), 11, "end", suave=True), texto(x - 6, y + h, t("grave"), 11, "end", suave=True),
            *[texto(x + w * f, y + h + 15, t("segundos", n=t.numero(f)), 11, suave=True) for f in (0, 0.5, 1)]]


def _escala(L: list[np.ndarray]) -> tuple[float, float]:
    todos = np.concatenate([a.ravel() for a in L])
    return float(np.percentile(todos, 5)), float(np.percentile(todos, 99.5))


def _leyenda_intensidad(x: float, y: float, t: Textos) -> list[str]:
    return [texto(x, y + 11, t("suave"), 12, "start", suave=True),
            *[f'<rect class="g-i{q}" x="{x + 44 + q * 20}" y="{y}" width="20" height="13" fill="{c}"/>' for q, c in enumerate(INTENSIDADES)],
            texto(x + 212, y + 11, t("fuerte"), 12, "start", suave=True)]


def sonidos(medias: list[tuple[int, str, int, np.ndarray]], t: Textos) -> str:
    """`medias`: número de clase, nombre, grabaciones y log-mel medio de cada clase."""
    medias = medias[:MAX_PANELES]
    menor, mayor = _escala([m for *_, m in medias])
    pos, ancho, alto = _rejilla(len(medias), 350, 212)
    piezas = []
    for (k, nombre, n, L), (x, y) in zip(medias, pos):
        piezas += [marca(k, x + 54, y + 11, 7), texto(x + 70, y + 17, nombre, 16, "start", True, maximo=20),
                   texto(x + 346, y + 17, t("sonidos_n", n=n), 12, "end", suave=True),
                   *_espectrograma(L, x + 46, y + 28, 300, 160, menor, mayor), *_ejes_sonido(x + 46, y + 28, 300, 160, t)]
    piezas += _leyenda_intensidad(62, alto, t)
    return svg(ancho, alto + 28, piezas, t("sonidos_titulo"), t("sonidos_descripcion"))


# --- Una entrada: qué parte decide --------------------------------------------------------------

def _caidas(predecir: Predecir, variantes: list) -> tuple[list[float], int, np.ndarray]:
    """Respuesta a la primera entrada, clase elegida y cuánto baja su seguridad con cada una de las demás."""
    p = np.asarray(predecir(variantes), dtype=np.float64)
    k = int(p[0].argmax())
    return p[0].tolist(), k, p[0, k] - p[1:, k]


def _respuesta(p: list[float], k: int, caidas: np.ndarray, dibujo: str) -> dict:
    return {"probabilidades": p, "clase": k, "caidas": [round(float(v), 4) for v in caidas], "svg": dibujo}


def explicar_texto(frase: str, clases: list[str], predecir: Predecir, t: Textos) -> dict:
    trozos = frase.split()
    visibles = trozos[:MAX_PALABRAS]
    variantes = [frase] + [" ".join(trozos[:i] + trozos[i + 1:]) or " " for i in range(len(visibles))]
    p, k, caidas = _caidas(predecir, variantes)
    tope = max(float(np.abs(caidas).max(initial=0)), 0.02)
    centro, medio = 400.0, 170.0
    piezas = [marca(k, centro + 12, 18, 6), texto(centro + 26, 23, t("a_favor", clase=clases[k]), 13, "start", maximo=36),
              texto(centro - 12, 23, t("en_contra"), 13, "end", suave=True)]
    for i, (palabra, v) in enumerate(zip(visibles, caidas)):
        y = 40 + i * 28
        piezas.append(texto(centro - medio - 52, y + 15, palabra, 15, "end", maximo=20))
        if abs(v) < 0.005:
            piezas.append(texto(centro + 6, y + 14, t.porcentaje(0), 12, "start", suave=True))
            continue
        largo = medio * v / tope
        piezas.append(_barra(centro, y + 2, largo, 16, k if v > 0 else 99, palabra))
        piezas.append(texto(centro + largo + (6 if v > 0 else -6), y + 14, t.porcentaje(abs(v)) if v > 0 else "-" + t.porcentaje(abs(v)), 12,
                            "start" if v > 0 else "end", suave=True))
    alto = 40 + len(visibles) * 28
    piezas.append(trazo(f"M{centro:.0f} 34V{alto + 2}", 1.5))
    return _respuesta(p, k, caidas, svg(660, alto + 14, piezas, t("frase_titulo", clase=clases[k]), t("frase_descripcion")))


def explicar_sonido(x: np.ndarray, clases: list[str], predecir: Predecir, t: Textos) -> dict:
    """`x`: un segundo a 16 kHz entre -1 y 1. `predecir` recibe matrices como esta."""
    x = np.pad(np.asarray(x, dtype=np.float32)[:FS], (0, max(0, FS - len(x))))
    variantes, paso = [x], FS // MOMENTOS
    for i in range(MOMENTOS):
        v = x.copy()
        v[i * paso:(i + 1) * paso] = 0
        variantes.append(v)
    p, k, caidas = _caidas(predecir, variantes)
    tope = max(float(caidas.max()), 0.02)
    L = log_mel(x, LOG_MEL)
    menor, mayor = _escala([L])
    izq, w, base = 60.0, 540.0, 120.0
    piezas = [marca(k, izq + 6, 14, 6), texto(izq + 20, 19, t("a_favor", clase=clases[k]), 13, "start", maximo=50)]
    ancho = w / MOMENTOS
    for i, v in enumerate(caidas):
        alto = 74 * max(float(v), 0) / tope
        cx = izq + i * ancho
        if alto >= 1:
            r = min(4, alto)
            piezas.append(f'<path class="g-c{indice(k)}" fill="{color(k)}" d="M{cx + 2:.1f} {base:.1f}v{-(alto - r):.1f}q0 {-r:.1f} {r:.1f} {-r:.1f}'
                          f'h{ancho - 4 - 2 * r:.1f}q{r:.1f} 0 {r:.1f} {r:.1f}v{alto - r:.1f}z"/>')
        if v >= 0.005:
            piezas.append(texto(cx + ancho / 2, base - alto - 6, t.porcentaje(v), 11.5, suave=True))
    piezas.append(trazo(f"M{izq:.0f} {base:.0f}h{w:.0f}", 1.5))
    alto_total = base + 12 + 200
    piezas += [*_espectrograma(L, izq, base + 12, w, 200, menor, mayor), *_ejes_sonido(izq, base + 12, w, 200, t)]
    if caidas.max() < 0.05:
        piezas.append(texto(izq + w / 2, 62, t("nada_decide"), 13, suave=True))
    piezas += _leyenda_intensidad(izq, alto_total + 28, t)
    return _respuesta(p, k, caidas, svg(izq + w + 24, alto_total + 56, piezas, t("sonido_titulo", clase=clases[k]), t("sonido_descripcion")))


def explicar_imagen(img: Image.Image, clases: list[str], predecir: Predecir, t: Textos) -> dict:
    """`predecir` recibe imágenes. La foto no va en el dibujo: la pone el navegador en el hueco `g-foto`."""
    lado = 224
    img = ImageOps.fit(img.convert("RGB"), (lado, lado))   # el mismo recorte que ven los modelos
    pixeles = np.asarray(img)
    gris = pixeles.reshape(-1, 3).mean(0).astype(np.uint8)
    variantes, bordes = [img], np.linspace(0, lado, CASILLAS + 1).astype(int)
    for f in range(CASILLAS):
        for c in range(CASILLAS):
            v = pixeles.copy()
            v[bordes[f]:bordes[f + 1], bordes[c]:bordes[c + 1]] = gris
            variantes.append(Image.fromarray(v))
    p, k, caidas = _caidas(predecir, variantes)
    tope = max(float(caidas.max()), 0.05)
    s, fuertes = LADO_FOTO / CASILLAS, []
    piezas = [marca(k, 22, 20, 6), texto(36, 25, t("a_favor", clase=clases[k]), 13, "start", maximo=46),
              f'<g class="g-foto" data-x="12" data-y="38" data-lado="{LADO_FOTO}"/>']
    for i, v in enumerate(caidas):
        parte = max(float(v), 0) / tope
        x, y = 12 + (i % CASILLAS) * s, 38 + (i // CASILLAS) * s
        # Un velo tapa lo que no decide: se ve igual de bien sobre una foto de cualquier color.
        piezas.append(f'<rect class="g-velo" x="{x:.1f}" y="{y:.1f}" width="{s:.1f}" height="{s:.1f}" fill="#ffffff" '
                      f'fill-opacity="{0.8 * (1 - parte):.2f}"><title>{t.porcentaje(max(v, 0))}</title></rect>')
        if parte > 0.7:
            fuertes.append(f'<rect class="g-corte" x="{x + 1:.1f}" y="{y + 1:.1f}" width="{s - 2:.1f}" height="{s - 2:.1f}" fill="none" '
                           f'stroke="{TINTA}" stroke-width="2.5"/>')
            fuertes.append(caja(x + s / 2 - 21, y + s / 2 - 10, 42, 20, 5, "g-papel-caja", "#ffffff")
                          + texto(x + s / 2, y + s / 2 + 4, t.porcentaje(v), 12, fuerte=True))
    piezas += fuertes
    piezas.append(f'<rect class="g-marco" x="12" y="38" width="{LADO_FOTO}" height="{LADO_FOTO}" fill="none" stroke="{LINEA}"/>')
    alto = 38 + LADO_FOTO + 12
    if caidas.max() < 0.05:
        piezas.append(texto(12, alto + 14, t("nada_decide"), 13, "start", suave=True))
        alto += 24
    return _respuesta(p, k, caidas, svg(LADO_FOTO + 24, alto, piezas, t("imagen_titulo", clase=clases[k]), t("imagen_descripcion")))
