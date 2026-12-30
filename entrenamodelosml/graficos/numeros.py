"""Dibujos de los modelos de números: árbol, bosque, red y mapa de zonas.

Trabajan con el modelo portable abierto por el motor de referencia, siempre en las unidades de cada columna
(el modelo guarda sus límites normalizados). `Datos` son las filas del proyecto que se pintan como puntos.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field

import numpy as np

from ..exportadores.motor.motor import Modelo, _activar
from . import Textos
from .lienzo import (CAJA, LINEA, TINTA, caja, color, fondo, indice, leyenda, marca, recortar, svg, texto, trazo)

NIVELES = (2, 3, 4, 5)
NIVELES_DEFECTO = 3
MAX_MINIARBOLES = 12
MAX_PUNTOS = 300
MAX_ENTRADAS, MAX_NEURONAS = 10, 8
MAX_ROTULOS = 9      # pesos escritos entre dos capas
CERCANIA = 0.06      # del ancho del mapa: hasta dónde llega el parecido de una fila
CUADRICULA = 60


@dataclass
class Datos:
    """Filas (en sus unidades) y número de clase de cada una."""

    filas: np.ndarray = field(default_factory=lambda: np.zeros((0, 0)))
    etiquetas: np.ndarray = field(default_factory=lambda: np.zeros(0, dtype=int))


class ModeloNumeros:
    """El modelo con las cuentas por lotes que necesitan los dibujos."""

    def __init__(self, portable: dict):
        self.motor = Modelo(portable)
        self.clases = self.motor.clases
        r = self.motor.rasgos
        self.columnas = list(r["columnas"])
        self.media, self.escala = r["_media"].astype(np.float64), r["_escala"].astype(np.float64)
        self.cabeza = self.motor.cabeza
        self.tipo = self.cabeza["tipo"]
        self.arboles = self.cabeza["arboles"] if self.tipo == "bosque" else []
        self.vistas = np.asarray(self.cabeza["clases_vistas"], dtype=int) if self.arboles else None
        self.red = self.motor.red if self.motor.red and all(n["op"] == "densa" for n in self.motor.red.nodos) else None

    def normalizar(self, X) -> np.ndarray:
        return ((np.asarray(X, np.float32) - self.media.astype(np.float32)) / self.escala.astype(np.float32)).astype(np.float32)

    def limite(self, arbol: dict, i: int) -> float:
        f = int(arbol["rasgo"][i])
        return float(float(arbol["umbral"][i]) * self.escala[f] + self.media[f])

    def clase_nodo(self, arbol: dict, i: int) -> int:
        return int(self.vistas[int(np.argmax(arbol["valor"][i]))])

    def camino(self, arbol: dict, x: np.ndarray) -> list[int]:
        i, pasos = 0, [0]
        while arbol["izq"][i] >= 0:
            i = int(arbol["izq"][i] if x[arbol["rasgo"][i]] <= arbol["umbral"][i] else arbol["der"][i])
            pasos.append(i)
        return pasos

    def nodos_de(self, arbol: dict, Xn: np.ndarray) -> list[np.ndarray]:
        """Filas que pasan por cada nodo."""
        reparto: list = [np.zeros(0, dtype=int)] * len(arbol["izq"])
        pendientes = [(0, np.arange(len(Xn)))]
        while pendientes:
            i, filas = pendientes.pop()
            reparto[i] = filas
            if arbol["izq"][i] >= 0:
                si = Xn[filas, arbol["rasgo"][i]] <= arbol["umbral"][i]
                pendientes += [(int(arbol["izq"][i]), filas[si]), (int(arbol["der"][i]), filas[~si])]
        return reparto

    def vecinos(self, x: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        d = np.sqrt(((self.cabeza["memoria"].astype(np.float64) - x.astype(np.float64)) ** 2).sum(1))
        cerca = np.argsort(d, kind="stable")[:min(self.cabeza["k"], len(d))]
        return cerca, d[cerca]

    def clases_de(self, X) -> np.ndarray:
        """Clase ganadora de muchas filas a la vez (las mismas cuentas que el motor, por lotes)."""
        Xn = self.normalizar(X)
        if self.tipo == "bosque":
            p = np.zeros((len(Xn), len(self.vistas)))
            for a in self.arboles:
                nodo = np.zeros(len(Xn), dtype=int)
                while True:
                    dentro = np.nonzero(a["izq"][nodo] >= 0)[0]
                    if not len(dentro):
                        break
                    n = nodo[dentro]
                    si = Xn[dentro, a["rasgo"][n]] <= a["umbral"][n]
                    nodo[dentro] = np.where(si, a["izq"][n], a["der"][n])
                p += a["valor"][nodo]
            return self.vistas[p.argmax(1)]
        if self.tipo == "knn":
            memoria, etiquetas = self.cabeza["memoria"].astype(np.float64), self.cabeza["etiquetas"]
            salida = np.zeros(len(Xn), dtype=int)
            for a in range(0, len(Xn), 512):
                trozo = Xn[a:a + 512].astype(np.float64)
                d = np.sqrt(((trozo[:, None] - memoria[None]) ** 2).sum(2))
                cerca = np.argsort(d, axis=1, kind="stable")[:, :self.cabeza["k"]]
                votos = np.zeros((len(trozo), len(self.clases)))
                for j in range(cerca.shape[1]):
                    filas = np.arange(len(trozo))
                    np.add.at(votos, (filas, etiquetas[cerca[:, j]]), 1 / (d[filas, cerca[:, j]] + 1e-6))
                salida[a:a + 512] = votos.argmax(1)
            return salida
        if self.red is not None and self.tipo == "ninguna":
            y = Xn
            for n in self.red.nodos:
                y = _activar(y @ n["w"] + (n["b"] if n.get("b") is not None else 0), n.get("act"))
            return y.argmax(1)
        return np.array([int(np.argmax(self.motor.probabilidades(x.tolist()))) for x in np.asarray(X)])

    def activaciones(self, x: np.ndarray) -> list[np.ndarray]:
        capas = [x]
        for n in self.red.nodos:
            capas.append(_activar(capas[-1] @ n["w"] + (n["b"] if n.get("b") is not None else 0), n.get("act")))
        return capas

    def peso_columnas(self, datos: Datos) -> np.ndarray:
        """Cuánto usa el modelo cada columna, para elegir las dos del mapa."""
        n = len(self.columnas)
        if self.arboles:
            p = np.zeros(n)
            for a in self.arboles:
                pendientes = [(0, 1.0)]
                while pendientes:
                    i, parte = pendientes.pop()
                    if a["izq"][i] >= 0:
                        p[a["rasgo"][i]] += parte
                        pendientes += [(int(a["izq"][i]), parte / 2), (int(a["der"][i]), parte / 2)]
            return p
        if self.red is not None:
            return np.abs(self.red.nodos[0]["w"]).sum(1)
        X, y = (self.cabeza["memoria"], self.cabeza["etiquetas"]) if self.tipo == "knn" else \
            (self.normalizar(datos.filas) if len(datos.filas) else np.zeros((0, n)), datos.etiquetas)
        if not len(X):
            return np.arange(n, 0, -1.0)
        medias = np.array([X[y == c].mean(0) for c in np.unique(y)])
        dentro = np.mean([X[y == c].std(0) for c in np.unique(y)], axis=0)
        return medias.std(0) / (dentro + 0.1)


def disponibles(m: ModeloNumeros) -> list[str]:
    tipos = []
    if m.arboles:
        tipos.append("arbol" if len(m.arboles) == 1 else "bosque")
    if m.red is not None:
        tipos.append("red")
    if len(m.columnas) > 1:
        tipos.append("mapa")
    return tipos


# --- Árbol ------------------------------------------------------------------------------------

def _profundidad(a: dict, i: int = 0) -> int:
    return 0 if a["izq"][i] < 0 else 1 + max(_profundidad(a, int(a["izq"][i])), _profundidad(a, int(a["der"][i])))


def _preguntas(a: dict, i: int) -> int:
    return 0 if a["izq"][i] < 0 else 1 + _preguntas(a, int(a["izq"][i])) + _preguntas(a, int(a["der"][i]))


def _colocar(a: dict, niveles: int, paso_x: float, paso_y: float, x0: float, y0: float) -> dict[int, tuple[float, float, int]]:
    """Posición de cada nodo visible: las hojas seguidas y cada pregunta encima de las suyas."""
    pos: dict[int, tuple[float, float, int]] = {}
    hojas = [0]

    def nodo(i: int, nivel: int) -> float:
        if a["izq"][i] < 0 or nivel == niveles:
            x = x0 + hojas[0] * paso_x
            hojas[0] += 1
        else:
            x = (nodo(int(a["izq"][i]), nivel + 1) + nodo(int(a["der"][i]), nivel + 1)) / 2
        pos[i] = (x, y0 + nivel * paso_y, nivel)
        return x

    nodo(0, 0)
    return pos


def _tira(m: ModeloNumeros, a: dict, i: int, x: float, y: float, datos: Datos, filas: np.ndarray, t: Textos) -> list[str]:
    """Las filas que llegan a una pregunta, colocadas según la medida por la que pregunta, y su límite."""
    f, limite = int(a["rasgo"][i]), m.limite(a, i)
    valores = datos.filas[filas, f]
    menor, mayor = min(valores.min(), limite), max(valores.max(), limite)
    ancho, casillas = 180.0, 20
    ex = lambda v: x - ancho / 2 + ancho * (v - menor) / ((mayor - menor) or 1)  # noqa: E731
    casilla = np.minimum((casillas * (valores - menor) / ((mayor - menor) or 1)).astype(int), casillas - 1)
    # Un punto queda siempre en su lado del límite aunque comparta casilla con los del otro.
    lado = valores > limite
    alturas = {}
    for c, d in zip(casilla, lado):
        alturas[(c, d)] = alturas.get((c, d), 0) + 1
    paso = min(7.0, 34.0 / max(alturas.values()))
    piezas, vistos = [], {}
    for j in np.argsort(datos.etiquetas[filas], kind="stable"):
        clave = (casilla[j], lado[j])
        h = vistos[clave] = vistos.get(clave, -1) + 1
        px = ex(menor + (casilla[j] + 0.5) * (mayor - menor) / casillas)
        cx = max(px, ex(limite) + 4) if lado[j] else min(px, ex(limite) - 4)
        piezas.append(marca(int(datos.etiquetas[filas[j]]), cx, y - 5 - h * paso, 3.4))
    return [trazo(f"M{x - ancho / 2 - 6:.1f} {y:.1f}h{ancho + 12:.0f}", 1), *piezas,
            trazo(f"M{ex(limite):.1f} {y - 44:.1f}v50", 2, "g-corte", TINTA, 'stroke-dasharray="4 3"'),
            texto(x - ancho / 2 - 4, y + 15, t.numero(menor), 11, "start", suave=True),
            texto(x + ancho / 2 + 4, y + 15, t.numero(mayor), 11, "end", suave=True)]


def _recuento(m: ModeloNumeros, etiquetas: np.ndarray) -> list[tuple[int, int]]:
    cuentas = np.bincount(etiquetas, minlength=len(m.clases))
    return [(int(c), int(cuentas[c])) for c in np.argsort(-cuentas, kind="stable") if cuentas[c]]


def arbol(m: ModeloNumeros, datos: Datos, t: Textos, niveles: int = NIVELES_DEFECTO, numero: int = 0, detalle: bool = False) -> str:
    a = m.arboles[numero]
    con_filas = len(datos.filas) > 0
    reparto = m.nodos_de(a, m.normalizar(datos.filas)) if con_filas else None
    alto_caja = 104 if con_filas else 44
    extra = 20 if detalle else 0
    paso_y = alto_caja + 84 + extra
    pos = _colocar(a, niveles, 176, paso_y, 124, 30)
    ancho = max(p[0] for p in pos.values()) + 124
    fondo_dibujo = max(y + (alto_caja if a["izq"][i] >= 0 and nivel < niveles else 56) + extra for i, (_, y, nivel) in pos.items())
    piezas, ramas, clases_vistas = [], [], set()
    total = max(len(datos.filas), 1)
    for i, (x, y, nivel) in pos.items():
        pregunta = a["izq"][i] >= 0
        cortado = pregunta and nivel == niveles
        n = len(reparto[i]) if reparto else None
        cuerpo = []
        if pregunta and not cortado:
            f = int(a["rasgo"][i])
            for hijo, rotulo, signo in ((int(a["izq"][i]), t("si"), -1), (int(a["der"][i]), t("no"), 1)):
                hx, hy, _ = pos[hijo]
                grosor = 1.5 + 9 * len(reparto[hijo]) / total if reparto else 2.5
                y1, y2 = y + alto_caja + extra, hy
                medio = (y1 + y2) / 2
                ramas.append(trazo(f"M{x:.1f} {y1:.1f}C{x:.1f} {medio:.1f} {hx:.1f} {medio:.1f} {hx:.1f} {y2:.1f}", grosor,
                                   extra=f'data-rama="{hijo}"'))
                ramas.append(texto((x + hx) / 2 + signo * 14, medio - 6, rotulo, 14, "end" if signo < 0 else "start", True))
            cuerpo.append(caja(x - 104, y, 208, alto_caja + extra))
            cuerpo.append(texto(x, y + 24, t("pregunta", columna=recortar(m.columnas[f], 18), limite=t.numero(m.limite(a, i))), 14.5,
                                fuerte=True))
            if con_filas and n:
                cuerpo += _tira(m, a, i, x, y + 82, datos, reparto[i], t)
            elif con_filas:
                cuerpo.append(texto(x, y + 66, t("sin_filas"), 12, suave=True))
            nota = f"{m.columnas[f]} ≤ {t.numero(m.limite(a, i), 6)}"
        elif cortado:
            q = _preguntas(a, i)
            cuerpo += [caja(x - 80, y, 160, 56, 28, extra='stroke-dasharray="5 4"'),
                       texto(x, y + 24, "…", 18, fuerte=True), texto(x, y + 43, t("mas_preguntas", n=q), 12, suave=True)]
            nota = t("mas_preguntas", n=q)
        else:
            c = m.clase_nodo(a, i)
            clases_vistas.add(c)
            parte = float(a["valor"][i].max() / max(a["valor"][i].sum(), 1e-12))
            cuerpo += [caja(x - 80, y, 160, 56, 28, f"g-f{indice(c)} g-b{indice(c)}", fondo(c), color(c)),
                       marca(c, x - 58, y + 24, 7), texto(x - 44, y + 25, m.clases[c], 15, "start", True, maximo=13),
                       texto(x - 44, y + 43, t("hoja_filas", n=n) if n is not None else t.porcentaje(parte), 12, "start", suave=True)]
            nota = f"{m.clases[c]} · {t.porcentaje(parte)}"
        if detalle:
            yd = y + (alto_caja + 6 if pregunta and not cortado else 74)
            valores = [(int(m.vistas[k]), float(v)) for k, v in enumerate(a["valor"][i] / max(a["valor"][i].sum(), 1e-12)) if v >= 0.005]
            valores.sort(key=lambda p: -p[1])
            px = x - 92
            for c, v in valores[:4]:
                cuerpo += [marca(c, px + 5, yd, 4), texto(px + 13, yd + 4, t.porcentaje(v), 11, "start", suave=True)]
                px += 48
        if reparto:
            clases_vistas.update(int(c) for c in np.unique(datos.etiquetas[reparto[i]]))
        piezas.append(f'<g data-nodo="{i}">{"".join(cuerpo)}<title>{_e(nota)}</title></g>')
    pie, alto_pie = leyenda(m.clases, 20, fondo_dibujo + 40, ancho - 40, clases_vistas, t("otras_clases"))
    profundidad = _profundidad(a)
    titulo = t("arbol_titulo") if len(m.arboles) == 1 else t("arbol_n_titulo", n=numero + 1, total=len(m.arboles))
    return svg(ancho, fondo_dibujo + 32 + alto_pie, ramas + piezas + pie, titulo,
               t("arbol_descripcion", preguntas=_preguntas(a, 0), profundidad=profundidad))


def _e(s: str) -> str:
    from html import escape

    return escape(str(s))


# --- Bosque -----------------------------------------------------------------------------------

def bosque(m: ModeloNumeros, datos: Datos, t: Textos) -> str:
    """Los primeros árboles en pequeño: solo su forma y la clase de cada respuesta."""
    muestra = m.arboles[:MAX_MINIARBOLES]
    en_fila, w, h = 4, 200, 170
    filas = math.ceil(len(muestra) / en_fila)
    piezas, vistas = [], set()
    for n, a in enumerate(muestra):
        x0, y0 = 12 + (n % en_fila) * (w + 12), 12 + (n // en_fila) * (h + 12)
        niveles = min(_profundidad(a), 6)
        pos = _colocar(a, niveles, 1, 1, 0, 0)
        ancho = max(p[0] for p in pos.values()) or 1
        px = lambda v: x0 + 16 + (w - 32) * (v / ancho if ancho > 0 else 0.5)  # noqa: E731
        py = lambda v: y0 + 40 + (h - 58) * v / max(niveles, 1)  # noqa: E731
        ramas, nodos = [], []
        for i, (x, y, nivel) in pos.items():
            pregunta = a["izq"][i] >= 0
            if pregunta and nivel < niveles:
                for hijo in (int(a["izq"][i]), int(a["der"][i])):
                    ramas.append(trazo(f"M{px(x):.1f} {py(y):.1f}L{px(pos[hijo][0]):.1f} {py(pos[hijo][1]):.1f}", 1.5,
                                       extra=f'data-rama="{hijo}"'))
                nodos.append(f'<circle class="g-nudo" cx="{px(x):.1f}" cy="{py(y):.1f}" r="2.5" fill="{TINTA}"/>')
            elif pregunta:
                nodos.append(texto(px(x), py(y) + 6, "…", 12, suave=True))
            else:
                c = m.clase_nodo(a, i)
                vistas.add(c)
                nodos.append(marca(c, px(x), py(y), min(5.5, 70 / (ancho + 1) + 2)))
        piezas.append(f'<g data-arbol="{n}">{caja(x0, y0, w, h)}{texto(x0 + 12, y0 + 22, t("arbol_n", n=n + 1), 13, "start", True)}'
                      f'{"".join(ramas + nodos)}</g>')
    ancho, alto = 12 + min(len(muestra), en_fila) * (w + 12), 12 + filas * (h + 12)
    if len(m.arboles) > len(muestra):
        piezas.append(texto(16, alto + 16, t("bosque_resto", n=len(muestra), total=len(m.arboles)), 13, "start", suave=True))
        alto += 24
    pie, alto_pie = leyenda(m.clases, 16, alto + 20, ancho - 32, vistas, t("otras_clases"))
    return svg(ancho, alto + 12 + alto_pie, piezas + pie, t("bosque_titulo", total=len(m.arboles)),
               t("bosque_descripcion", total=len(m.arboles)))


# --- Red --------------------------------------------------------------------------------------

def _elegidas(m: ModeloNumeros) -> list[np.ndarray]:
    """Columnas y neuronas que se dibujan: las que más pesan en las conexiones de cada capa."""
    capas = m.red.nodos
    salida = [np.sort(np.argsort(-np.abs(capas[0]["w"]).sum(1), kind="stable")[:MAX_ENTRADAS])]
    for antes, despues in zip(capas[:-1], capas[1:]):
        fuerza = np.sqrt((antes["w"] ** 2).sum(0)) * np.sqrt((despues["w"] ** 2).sum(1))
        salida.append(np.sort(np.argsort(-fuerza, kind="stable")[:MAX_NEURONAS]))
    return [*salida, np.arange(min(len(m.clases), MAX_NEURONAS))]


def red(m: ModeloNumeros, datos: Datos, t: Textos, detalle: bool = False) -> str:
    elegidas = _elegidas(m)
    capas = m.red.nodos
    mayor = max(len(e) for e in elegidas)
    paso, izquierda, entre = 58, 190, 230 if len(capas) < 3 else 180
    alto = 70 + mayor * paso
    pos = [[(izquierda + c * entre, 54 + (mayor - len(e)) * paso / 2 + (j + 0.5) * paso) for j in range(len(e))]
           for c, e in enumerate(elegidas)]
    ancho = pos[-1][0][0] + 210
    lineas, rotulos, nodos = [], [], []
    for c, capa in enumerate(capas):
        w = capa["w"][np.ix_(elegidas[c], elegidas[c + 1])]
        tope = np.abs(w).max() or 1
        con_numero = np.sort(np.abs(w), axis=None)[-MAX_ROTULOS:][0] / tope
        for i in range(w.shape[0]):
            for j in range(w.shape[1]):
                f = abs(w[i, j]) / tope
                if f < 0.12:
                    continue
                (x1, y1), (x2, y2) = pos[c][i], pos[c + 1][j]
                negativo = "" if w[i, j] > 0 else ' stroke-dasharray="7 5"'
                lineas.append(trazo(f"M{x1:.0f} {y1:.0f}L{x2:.0f} {y2:.0f}", 0.6 + 4.4 * f, "g-peso", TINTA,
                                    f'stroke-opacity="{0.2 + 0.5 * f:.2f}" data-de="{c}-{elegidas[c][i]}" data-a="{c + 1}-{elegidas[c + 1][j]}"'
                                    + negativo))
                if detalle and f >= con_numero:
                    lugar = 0.3 + 0.4 * ((i + j) % 3) / 2
                    rotulos.append(f'<g>{caja(x1 + (x2 - x1) * lugar - 19, y1 + (y2 - y1) * lugar - 9, 38, 17, 5, "g-papel-caja", "#ffffff")}'
                                   f'{texto(x1 + (x2 - x1) * lugar, y1 + (y2 - y1) * lugar + 4, t.numero(w[i, j], 2), 11)}</g>')
    ultima = len(elegidas) - 1
    for c, e in enumerate(elegidas):
        for j, k in enumerate(e):
            x, y = pos[c][j]
            r = 17 if c in (0, ultima) else 20
            if c == ultima:
                aspecto = f'class="g-f{indice(k)} g-b{indice(k)}" fill="{fondo(k)}" stroke="{color(k)}"'
            else:
                aspecto = f'class="g-caja" fill="{CAJA}" stroke="{TINTA if c == 0 else LINEA}"'
            pieza = [f'<circle {aspecto} cx="{x:.0f}" cy="{y:.0f}" r="{r}" stroke-width="2"/>']
            if c == ultima:
                pieza += [marca(int(k), x, y, 6), texto(x + 28, y + 5, m.clases[k], 14, "start", True, maximo=16),
                          texto(x + 28, y + 22, "", 13, "start", suave=True, extra='data-cifra=""')]
            else:
                pieza.append(f'<circle class="g-activa" data-relleno="{r - 3}" cx="{x:.0f}" cy="{y:.0f}" r="0" fill="{TINTA}"/>')
            if c == 0:
                pieza += [texto(x - 26, y + 1, m.columnas[k], 13, "end", maximo=20), texto(x - 26, y + 17, "", 12, "end", suave=True,
                                                                                         extra='data-cifra=""')]
            nodos.append(f'<g data-neurona="{c}-{k}">{"".join(pieza)}</g>')
        rotulo = t("red_entrada") if c == 0 else t("red_salida") if c == ultima else t("red_capa", n=c) if ultima > 2 else t("red_neuronas")
        nodos.append(texto(pos[c][0][0], 26, rotulo, 13, fuerte=True))
        total = len(m.columnas) if c == 0 else len(m.clases) if c == ultima else capas[c]["w"].shape[0]
        if total > len(e):
            nodos.append(texto(pos[c][0][0], 44, t("red_parte", n=len(e), total=total), 11, suave=True))
    y = alto
    pie = [trazo(f"M20 {y}h34", 3.5, "g-peso", TINTA, 'stroke-opacity="0.7"'), texto(62, y + 5, t("red_a_favor"), 13, "start"),
           trazo(f"M20 {y + 24}h34", 3.5, "g-peso", TINTA, 'stroke-opacity="0.7" stroke-dasharray="7 5"'),
           texto(62, y + 29, t("red_en_contra"), 13, "start")]
    return svg(ancho, alto + 46, lineas + rotulos + nodos + pie, t("red_titulo"), t("red_descripcion"))


# --- Mapa de zonas ----------------------------------------------------------------------------

def elegir_ejes(m: ModeloNumeros, datos: Datos, x: str | None = None, y: str | None = None) -> tuple[int, int]:
    orden = [int(i) for i in np.argsort(-m.peso_columnas(datos), kind="stable")]
    a = m.columnas.index(x) if x in m.columnas else None
    b = m.columnas.index(y) if y in m.columnas else None
    if a is None:
        a = next(i for i in orden if i != b)
    if b is None or b == a:
        b = next(i for i in orden if i != a)
    return a, b


def _puntos(m: ModeloNumeros, datos: Datos) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Filas que se pintan, su clase y su número. En «vecinos» son las que recuerda el modelo."""
    X, y = datos.filas, datos.etiquetas
    if m.tipo == "knn":
        X, y = m.cabeza["memoria"] * m.escala + m.media, m.cabeza["etiquetas"]
    n = len(X)
    elegidas = np.arange(n) if n <= MAX_PUNTOS else np.linspace(0, n - 1, MAX_PUNTOS).astype(int)
    return X, y, elegidas


def _rango(m: ModeloNumeros, X: np.ndarray, c: int, fila) -> tuple[float, float]:
    if len(X):
        menor, mayor = float(X[:, c].min()), float(X[:, c].max())
    else:   # sin filas: alrededor de los límites del modelo o de su media
        limites = [m.limite(a, i) for a in m.arboles for i in range(len(a["izq"])) if a["izq"][i] >= 0 and a["rasgo"][i] == c]
        menor, mayor = (min(limites), max(limites)) if limites else (m.media[c] - 2 * m.escala[c], m.media[c] + 2 * m.escala[c])
        margen = (mayor - menor) or max(abs(mayor), 1.0)
        menor, mayor = menor - margen / 2, mayor + margen / 2
    if fila is not None:
        menor, mayor = min(menor, fila[c]), max(mayor, fila[c])
    margen = 0.06 * ((mayor - menor) or max(abs(mayor), 1.0))
    return menor - margen, mayor + margen


def _lugar_nombre(G: np.ndarray, clase: int, puntos: np.ndarray, largo: float, alto: float) -> tuple[float, float] | None:
    """Casilla (fila, columna) para escribir el nombre dentro de la zona de la clase, lejos de los puntos.

    `puntos` está en casillas, y `largo` y `alto` son la mitad del cartel. None si no cabe sin tapar nada.
    """
    n = len(G)
    dentro = np.pad(G == clase, 1)
    for _ in range(3):
        dentro = dentro & np.roll(dentro, 1, 0) & np.roll(dentro, -1, 0) & np.roll(dentro, 1, 1) & np.roll(dentro, -1, 1)
    sitios = np.argwhere(dentro[1:-1, 1:-1])
    sitios = sitios[(sitios[:, 1] >= largo) & (sitios[:, 1] <= n - 1 - largo)]
    if not len(sitios):
        return None
    propio = np.argwhere(G == clase).mean(0)
    al_centro = np.hypot(*(sitios - propio).T) / n
    if len(puntos):
        d = np.maximum(np.abs(sitios[:, None, 0] - puntos[None, :, 0]) / alto, np.abs(sitios[:, None, 1] - puntos[None, :, 1]) / largo)
        libre = d.min(1)
        sitios, al_centro = sitios[libre > 1], al_centro[libre > 1]
    return tuple(sitios[int(al_centro.argmin())]) if len(sitios) else None


def _rellenar(puntos: np.ndarray, X: np.ndarray, pesos: np.ndarray, cx: int, cy: int, ancho: float, alto: float) -> np.ndarray:
    """Completa cada punto del mapa con las demás medidas de las filas cercanas (media según su distancia).

    Con las demás medidas fijas en un valor central, las filas aparecían en zonas de otra clase aunque el
    modelo las acertase: ese punto central no se parece a ninguna fila de verdad.
    """
    d = ((puntos[:, None, cx] - X[None, :, cx]) / ancho) ** 2 + ((puntos[:, None, cy] - X[None, :, cy]) / alto) ** 2
    d = -d / (2 * CERCANIA ** 2) + np.log(pesos)
    w = np.exp(d - d.max(1, keepdims=True))
    completos = (w / w.sum(1, keepdims=True)) @ X
    completos[:, [cx, cy]] = puntos[:, [cx, cy]]
    return completos


def mapa(m: ModeloNumeros, datos: Datos, t: Textos, x: str | None = None, y: str | None = None, fila=None) -> str:
    """Qué diría el modelo en cada punto de dos medidas, con las demás como en las filas cercanas (y en `fila`)."""
    cx, cy = elegir_ejes(m, datos, x, y)
    X, etiquetas, elegidas = _puntos(m, datos)
    X = X.reshape(-1, len(m.columnas))
    fila = None if fila is None else np.asarray(fila, dtype=np.float64)
    (x1, x2), (y1, y2) = _rango(m, X, cx, fila), _rango(m, X, cy, fila)
    izq, sup, w, h, n = 78, 16, 540, 400, CUADRICULA
    gx, gy = x1 + (np.arange(n) + 0.5) * (x2 - x1) / n, y1 + (np.arange(n) + 0.5) * (y2 - y1) / n
    puntos = np.tile(np.asarray(m.media, dtype=np.float64), (n * n, 1))
    puntos[:, cx], puntos[:, cy] = np.tile(gx, n), np.repeat(gy, n)
    # La fila probada cuenta como varias, para que su zona sea la respuesta que le da el modelo.
    cercanas = X[elegidas] if fila is None else np.vstack([X[elegidas], fila[None]])
    if len(cercanas) and len(m.columnas) > 2:
        pesos = np.ones(len(cercanas))
        if fila is not None:
            pesos[-1] = 10
        puntos = _rellenar(puntos, cercanas, pesos, cx, cy, x2 - x1, y2 - y1)
    G = m.clases_de(puntos).reshape(n, n)
    ex = lambda v: izq + w * (v - x1) / (x2 - x1)  # noqa: E731
    ey = lambda v: sup + h - h * (v - y1) / (y2 - y1)  # noqa: E731
    piezas = []
    for c in np.unique(G):
        d = []
        for r in range(n):
            borde = np.flatnonzero(np.diff(np.concatenate([[0], (G[r] == c).astype(int), [0]])))
            for a, b in zip(borde[::2], borde[1::2]):
                d.append(f"M{izq + a * w / n:.1f} {sup + h - (r + 1) * h / n:.1f}h{(b - a) * w / n:.1f}v{h / n + 0.4:.1f}h{-(b - a) * w / n:.1f}z")
        piezas.append(f'<path class="g-f{indice(c)}" d="{"".join(d)}" fill="{fondo(c)}" shape-rendering="crispEdges"><title>{_e(m.clases[c])}</title></path>')
    # Las líneas hasta los vecinos, debajo de los puntos.
    if fila is not None and m.tipo == "knn":
        for j in m.vecinos(m.normalizar(fila[None])[0])[0]:
            piezas.append(trazo(f"M{ex(fila[cx]):.1f} {ey(fila[cy]):.1f}L{ex(X[j, cx]):.1f} {ey(X[j, cy]):.1f}", 2.5, "g-corte", TINTA))
            elegidas = np.union1d(elegidas, [j])
    for j in elegidas:
        piezas.append(marca(int(etiquetas[j]), ex(X[j, cx]), ey(X[j, cy]), 5, aro=True,
                            titulo=f"{m.clases[int(etiquetas[j])]}: {t.numero(X[j, cx])}; {t.numero(X[j, cy])}"))
    marcas = np.array([[(ys - y1) / (y2 - y1) * n, (xs - x1) / (x2 - x1) * n] for xs, ys in
                       [*X[elegidas][:, [cx, cy]], *([] if fila is None else [fila[[cx, cy]]])]]) if len(elegidas) or fila is not None else np.zeros((0, 2))
    for c in np.unique(G):
        nombre = recortar(m.clases[c], 16)
        largo = 7.6 * len(nombre) + 14
        lugar = _lugar_nombre(G, c, marcas, (largo / 2 + 9) * n / w, 20 * n / h)
        if lugar:
            px, py = izq + (lugar[1] + 0.5) * w / n, sup + h - (lugar[0] + 0.5) * h / n
            piezas.append(caja(px - largo / 2, py - 11, largo, 21, 6, "g-papel-caja", "#ffffff") + texto(px, py + 5, nombre, 13, fuerte=True))
    if fila is not None:
        px, py = ex(fila[cx]), ey(fila[cy])
        piezas.append(f'<circle class="g-papel g-nuevo" cx="{px:.1f}" cy="{py:.1f}" r="10" fill="#ffffff" stroke="{TINTA}" stroke-width="3"/>'
                      + texto(px, py + 5, "?", 14, fuerte=True))
    piezas.append(f'<rect class="g-marco" x="{izq}" y="{sup}" width="{w}" height="{h}" fill="none" stroke="{LINEA}"/>')
    for f in (0, 0.5, 1):
        piezas += [texto(izq + w * f, sup + h + 17, t.numero(x1 + f * (x2 - x1), 3), 11, suave=True),
                   texto(izq - 7, sup + h - h * f + 4, t.numero(y1 + f * (y2 - y1), 3), 11, "end", suave=True)]
    piezas += [texto(izq + w / 2, sup + h + 38, m.columnas[cx], 14, fuerte=True, maximo=50),
               texto(20, sup + h / 2, m.columnas[cy], 14, fuerte=True, maximo=40, extra=f'transform="rotate(-90 20 {sup + h / 2:.0f})"')]
    alto = sup + h + 62
    otras = len(m.columnas) - 2
    if otras > 0:
        nota = t("mapa_otras" if len(cercanas) else "mapa_centro", n=otras)
        piezas.append(texto(izq, alto, nota, 12, "start", suave=True))
        alto += 22
    vistas = {int(c) for c in np.unique(G)} | {int(etiquetas[j]) for j in elegidas}
    pie, alto_pie = leyenda(m.clases, izq, alto + 4, w, vistas, t("otras_clases"))
    return svg(izq + w + 22, alto + alto_pie, piezas + pie, t("mapa_titulo", x=m.columnas[cx], y=m.columnas[cy]), t("mapa_descripcion"))


# --- Recorrido de un ejemplo --------------------------------------------------------------------

def recorrido(m: ModeloNumeros, fila, numero: int | None = None) -> dict:
    """Por dónde pasa una fila en cada dibujo del modelo, para señalarlo sin volver a dibujar."""
    fila = np.asarray(fila, dtype=np.float64)
    x = m.normalizar(fila[None])[0]
    p = m.motor.probabilidades(fila.tolist())
    r: dict = {"probabilidades": p, "clase": int(np.argmax(p))}
    if m.arboles:
        caminos = [m.camino(a, x) for a in m.arboles]
        votos = [m.clase_nodo(a, c[-1]) for a, c in zip(m.arboles, caminos)]
        r["caminos"] = caminos[:MAX_MINIARBOLES]
        r["votos"] = np.bincount(votos, minlength=len(m.clases)).tolist()
        a = m.arboles[0]
        if len(m.arboles) == 1:
            r["pasos"] = [{"columna": m.columnas[int(a["rasgo"][i])], "valor": float(fila[int(a["rasgo"][i])]),
                           "limite": m.limite(a, i), "si": bool(sig == a["izq"][i])}
                          for i, sig in zip(caminos[0][:-1], caminos[0][1:])]
    if m.tipo == "knn":
        cerca, distancias = m.vecinos(x)
        r["vecinos"] = [{"clase": int(m.cabeza["etiquetas"][j]), "distancia": round(float(d), 4),
                         "valores": [float(f"{v:.6g}") for v in m.cabeza["memoria"][j] * m.escala + m.media]}
                        for j, d in zip(cerca, distancias)]
    if m.red is not None:
        capas = m.activaciones(x)
        r["neuronas"] = [{str(int(k)): round(float(capa[k] / (np.abs(capa).max() or 1)), 3) for k in e}
                         for capa, e in zip(capas, _elegidas(m))]
        r["valores"] = fila.tolist()
        # La cuenta de la neurona ganadora, paso a paso.
        ultima, g = m.red.nodos[-1], r["clase"]
        partes = capas[-2] * ultima["w"][:, g]
        orden = np.argsort(-np.abs(partes), kind="stable")[:6]
        r["cuenta"] = {"sumandos": [{"neurona": int(k), "activacion": round(float(capas[-2][k]), 3),
                                     "peso": round(float(ultima["w"][k, g]), 3), "producto": round(float(partes[k]), 3)} for k in orden if partes[k]],
                       "resto": round(float(partes.sum() - partes[orden].sum()), 3), "sesgo": round(float(ultima["b"][g]), 3),
                       "total": round(float(partes.sum() + ultima["b"][g]), 3)}
    return r
