"""Cómo está hecho un modelo: qué entra, en qué se convierte, cómo se decide y qué responde.

Vale para cualquier algoritmo. Se dibuja con la descripción del modelo portable, sin abrir sus pesos. Si no
hay modelo portable (el módulo ya no está, le falta una biblioteca o no se puede exportar), se dibuja el
modelo teórico, sin cifras, y el dibujo lo dice.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field

from . import Textos
from .lienzo import CAJA, LINEA, PAPEL, TINTA, caja, color, indice, marca, svg, texto, trazo
from .otros import INTENSIDADES

ANCHO_TARJETA, HUECO, MARGEN = 196, 30, 16
ALTO_DIBUJO = 104
MAX_CLASES = 4
MAX_ETAPAS = 9
CAPAS_PREVIA = 10     # con más capas, la red es una ya entrenada (MobileNet, YAMNet); las que se entrenan enteras tienen menos

# Modelo teórico de cada módulo conocido: rasgos, si tiene red y clasificador.
TEORIA = {
    "texto_naive_bayes": ("bolsa", False, "lineal"), "texto_regresion": ("bolsa", False, "lineal"),
    "texto_red": ("secuencia", True, "ninguna"), "texto_frases": ("frases", False, "lineal"),
    "imagen_cnn": ("imagen", True, "ninguna"), "imagen_mobilenet": ("imagen", True, "ninguna"),
    "imagen_mobilenet96": ("imagen", True, "ninguna"), "imagen_knn": ("imagen", True, "knn"),
    "audio_cnn": ("log_mel", True, "ninguna"), "audio_sonidos": ("log_mel", True, "ninguna"),
    "audio_yamnet": ("yamnet", True, "lineal"), "audio_mfcc": ("mfcc", False, "otro"),
    "audio_palabras": ("palabra_microbit", False, "palabras"),
    "numeros_arbol": ("vector", False, "arbol"), "numeros_bosque": ("vector", False, "bosque"),
    "numeros_red": ("vector", True, "ninguna"), "numeros_vecinos": ("vector", False, "knn"),
    "numeros_microbit": ("vector", False, "bosque"), "numeros_kit_arduino": ("vector", False, "bosque"),
    "numeros_kit_microbit": ("vector", False, "bosque"), "demo_lineal": ("otro", False, "lineal"),
}
# Los rasgos que se explican igual.
RASGOS = {"bolsa": "bolsa", "secuencia": "secuencia", "frases": "frases", "imagen": "imagen", "log_mel": "espectro", "yamnet": "espectro",
          "palabra_microbit": "espectro", "mfcc": "mfcc", "vector": "vector"}
CABEZAS = {"lineal", "knn", "svm", "arbol", "bosque", "ninguna"}


@dataclass
class Etapa:
    """Una o varias capas seguidas con el mismo tamaño de salida."""

    forma: tuple[int, ...]
    papel: str            # entrada, formas, resumen, palabras o neuronas
    capas: int = 1


@dataclass
class Descripcion:
    tipo: str
    clases: list[str]
    rasgos: str
    cabeza: str
    con_red: bool
    teorico: bool = False
    etapas: list[Etapa] = field(default_factory=list)
    # Cifras de cada tarjeta: (clave del texto, valor).
    datos: dict[str, list[tuple[str, str | int]]] = field(default_factory=dict)
    previa: bool = False


# --- Leer el modelo ------------------------------------------------------------------------------

def _forma_salida(n: dict, formas: list[tuple[int, ...]]) -> tuple[int, ...]:
    x, op = formas[n["x"][0]], n["op"]
    if op in ("conv", "dwconv", "maxpool"):
        kh, kw = n["tam"] if op == "maxpool" else n["w"]["forma"][:2]
        t, b, i, d = n["relleno"]
        canales = n["w"]["forma"][3] if op == "conv" else x[2]
        return (x[0] + t + b - kh) // n["paso"][0] + 1, (x[1] + i + d - kw) // n["paso"][1] + 1, canales
    if op == "relleno":
        t, b, i, d = n["relleno"]
        return x[0] + t + b, x[1] + i + d, x[2]
    if op == "densa":
        return (n["w"]["forma"][1],)
    if op == "media":
        return (x[-1],)
    if op == "embedding":
        return (*x, n["w"]["forma"][1])
    if op == "forma":
        return tuple(n["forma"])
    return x


PAPELES = {"conv": "formas", "dwconv": "formas", "maxpool": "resumen", "media": "resumen", "densa": "neuronas", "embedding": "palabras"}


def etapas(red: dict) -> list[Etapa]:
    """Las capas agrupadas por el tamaño de su salida, para que una red de 50 capas quepa en el dibujo."""
    formas = [tuple(int(v) for v in red["entrada"])]
    salida = [Etapa(formas[0], "entrada", 0)]
    for n in red["nodos"]:
        f = _forma_salida(n, formas)
        formas.append(f)
        papel, ultima = PAPELES.get(n["op"]), salida[-1]
        if papel is None:       # sumas, activaciones y cambios de forma: no son capas para quien mira
            continue
        if papel == "formas" and ultima.papel == "formas" and ultima.forma[:2] == f[:2]:
            ultima.forma = f
            ultima.capas += 1
        else:
            salida.append(Etapa(f, papel))
    return salida


def _pesos(d) -> int:
    """Cuántos números hay en las tablas de una parte del modelo."""
    if isinstance(d, dict):
        return math.prod(d["forma"]) if "b64" in d else sum(_pesos(v) for v in d.values())
    return sum(_pesos(v) for v in d) if isinstance(d, list) else 0


def describir(portable: dict) -> Descripcion:
    r, c, red = portable["rasgos"], portable["cabeza"], portable.get("red")
    cabeza = "arbol" if c["tipo"] == "bosque" and len(c["arboles"]) == 1 else c["tipo"]
    d = Descripcion(portable["tipo"], list(portable["clases"]), r["tipo"], cabeza, bool(red))
    datos = d.datos
    if portable["tipo"] == "numeros":
        datos["entrada"] = [("medidas", len(r.get("columnas", [])))]
    if r["tipo"] in ("bolsa", "secuencia"):
        datos["preparar"] = [("palabras", len(r["vocabulario"]))]
    elif r["tipo"] == "frases":
        datos["preparar"] = [("numeros", r["dimension"])]
    elif r["tipo"] == "imagen":
        datos["preparar"] = [("puntos", f"{r['lado']} × {r['lado']}")]
    if red:
        d.etapas = etapas(red)
        capas = sum(e.capas for e in d.etapas)
        d.previa = capas > CAPAS_PREVIA
        datos["red"] = [("capas", capas), ("pesos", _pesos(red))]
    if cabeza == "knn":
        datos["decidir"] = [("ejemplos", c["memoria"]["forma"][0]), ("vecinos", c["k"])]
    elif cabeza == "svm":
        datos["decidir"] = [("ejemplos_frontera", c["vectores"]["forma"][0])]
    elif cabeza == "bosque":
        datos["decidir"] = [("arboles", len(c["arboles"]))]
    elif cabeza == "arbol":
        preguntas = c["arboles"][0]["izq"]["forma"][0] // 2   # un árbol con n nodos tiene (n - 1) / 2 preguntas
        datos["decidir"] = [("preguntas", preguntas)]
    elif cabeza != "ninguna":
        datos["decidir"] = [("pesos", _pesos(c))]
    return d


def teorico(tipo: str, clases: list[str], modulo: str) -> Descripcion:
    rasgos, red, cabeza = TEORIA.get(modulo, ("otro", False, "otro"))
    return Descripcion(tipo, list(clases), rasgos, cabeza, red, teorico=True)


# --- Dibujos pequeños de cada tarjeta. (x, y) es la esquina de un hueco de 164 × 104 -------------------

def _linea(x1: float, y1: float, x2: float, y2: float, ancho: float = 1.5) -> str:
    return trazo(f"M{x1:.1f} {y1:.1f}L{x2:.1f} {y2:.1f}", ancho)


def _punto(x: float, y: float, r: float = 6) -> str:
    return f'<circle class="g-caja g-corte" cx="{x:.1f}" cy="{y:.1f}" r="{r:g}" fill="{CAJA}" stroke="{TINTA}" stroke-width="1.5"/>'


def _barra(x: float, y: float, ancho: float, alto: float, tono: int = 4) -> str:
    return f'<rect class="g-i{tono}" x="{x:.1f}" y="{y:.1f}" width="{ancho:.1f}" height="{alto:.1f}" rx="2" fill="{INTENSIDADES[tono]}"/>'


def _celdas(x: float, y: float, valores: list[str], ancho: float, alto: float = 24) -> list[str]:
    piezas = []
    for i, v in enumerate(valores):
        piezas += [caja(x + i * ancho, y, ancho, alto, 2), texto(x + (i + 0.5) * ancho, y + alto / 2 + 4.5, v, 12)]
    return piezas


def _entrada(tipo: str, x: float, y: float, t: Textos) -> list[str]:
    if tipo == "texto":
        return [caja(x + 12, y + 14, 140, 58, 14), trazo(f"M{x + 40} {y + 72}l-6 18l24 -18"),
                *[_barra(x + 28 + a, y + b, w, 8, 3) for a, b, w in ((0, 32, 38), (46, 32, 60), (0, 50, 54), (62, 50, 28))]]
    if tipo == "imagen":
        return [caja(x + 24, y + 8, 116, 88, 4), marca(3, x + 112, y + 32, 9),
                f'<path class="g-i4" d="M{x + 30} {y + 90}l32 -46l22 28l14 -16l36 34z" fill="{INTENSIDADES[4]}"/>']
    if tipo == "audio":
        alturas = [6, 14, 28, 52, 74, 46, 66, 88, 58, 36, 50, 30, 16, 8]
        return [_barra(x + 12 + i * 10.2, y + 52 - h / 2, 6, h) for i, h in enumerate(alturas)]
    valores = [t.numero(v) for v in (0.3, 9.8, 1.2)]
    return [*_celdas(x + 16, y + 40, valores, 44), *[_barra(x + 16 + i * 44 + 6, y + 26, 32, 7, 3) for i in range(3)]]


def _preparar(rasgos: str, x: float, y: float, t: Textos) -> list[str]:
    if rasgos == "bolsa":
        return [p for i, n in enumerate((2, 0, 1, 3)) for p in
                (_barra(x + 20, y + 13 + i * 22, 52, 8, 3), *([_barra(x + 82, y + 10 + i * 22, 20 * n, 14)] if n else [_linea(x + 82, y + 10 + i * 22, x + 82, y + 24 + i * 22)]))]
    if rasgos == "secuencia":
        return [*[_barra(x + 12 + i * 36, y + 20, 28, 8, 3) for i in range(4)],
                *[_linea(x + 26 + i * 36, y + 34, x + 26 + i * 36, y + 50) for i in range(4)],
                *_celdas(x + 8, y + 54, ["12", "5", "48", "7"], 36)]
    if rasgos == "imagen":
        tonos = [0, 0, 1, 2, 1, 0, 0, 2, 4, 3, 1, 0, 1, 4, 6, 5, 2, 1, 3, 5, 7, 6, 4, 2, 4, 6, 7, 7, 5, 3]
        return _rejilla(tonos, 6, x + 22, y + 2, 20)
    if rasgos == "espectro":
        tonos = [0, 0, 1, 1, 0, 0, 0, 0, 0, 1, 3, 2, 1, 0, 0, 0, 1, 2, 5, 6, 4, 2, 1, 0, 0, 3, 6, 7, 6, 3, 1, 0, 0, 2, 4, 6, 5, 4, 2, 1]
        return _rejilla(tonos, 8, x + 10, y + 7, 18)
    if rasgos in ("mfcc", "frases"):
        alturas = [34, 62, 20, 74, 44, 12, 54, 28]
        return [*[_barra(x + 16 + i * 17, y + 90 - h, 12, h) for i, h in enumerate(alturas)], _linea(x + 12, y + 91, x + 152, y + 91)]
    if rasgos == "vector":
        return [p for i, v in enumerate((0.25, 0.7, 0.5)) for p in
                (_linea(x + 22, y + 24 + i * 28, x + 142, y + 24 + i * 28, 3), _punto(x + 22 + 120 * v, y + 24 + i * 28, 7))]
    return _celdas(x + 16, y + 40, ["0", "1", "1", "0"], 33)


def _rejilla(tonos: list[int], columnas: int, x: float, y: float, lado: float) -> list[str]:
    return [f'<rect class="g-i{q}" x="{x + (i % columnas) * lado:.1f}" y="{y + (i // columnas) * lado:.1f}" width="{lado - 1:g}" height="{lado - 1:g}"'
            f' fill="{INTENSIDADES[q]}"/>' for i, q in enumerate(tonos)]


def _mini_red(x: float, y: float, decide: bool) -> list[str]:
    """Si la red no decide, acaba en neuronas y no en clases."""
    capas = [[(x + 22 + 60 * c, y + 52 + (i - (n - 1) / 2) * 25) for i in range(n)] for c, n in enumerate((3, 4, 2))]
    lineas = [_linea(*a, *b, 1) for u, v in zip(capas, capas[1:]) for a in u for b in v]
    return [*lineas, *[_punto(px, py, 8) for capa in capas[:2] for px, py in capa], *[marca(i, px, py, 8) if decide else _punto(px, py, 8) for i, (px, py) in enumerate(capas[2])]]


def _mini_arbol(x: float, y: float, s: float, hojas: tuple[int, ...]) -> list[str]:
    raiz, medios = (x, y), [(x - 24 * s, y + 32 * s), (x + 24 * s, y + 32 * s)]
    finales = [(x + dx * s, y + 64 * s) for dx in (-36, -12, 12, 36)]
    ramas = [_linea(*raiz, *m) for m in medios] + [_linea(*medios[i // 2], *f) for i, f in enumerate(finales)]
    return [*ramas, *[_punto(*p, 5 * s) for p in (raiz, *medios)], *[marca(k, *f, 6 * s) for k, f in zip(hojas, finales)]]


# Puntos inventados para explicar los vecinos y la frontera: posición y clase.
NUBE = [(20, 22, 0), (38, 40, 0), (24, 62, 0), (52, 20, 0), (58, 56, 0), (104, 78, 1), (122, 54, 1), (142, 76, 1), (110, 34, 1), (146, 38, 1)]


def _decidir(cabeza: str, x: float, y: float) -> list[str]:
    if cabeza == "lineal":
        filas = [(0, 34, 1), (1, 58, 1), (0, 22, 1), (1, 40, -1)]
        piezas = [_linea(x + 82, y + 6, x + 82, y + 98)]
        for i, (k, largo, signo) in enumerate(filas):
            px = x + 82 if signo > 0 else x + 82 - largo
            piezas.append(f'<rect class="g-c{k}" x="{px}" y="{y + 12 + i * 22}" width="{largo}" height="14" rx="2" fill="{color(k)}"/>')
        return piezas
    if cabeza == "knn":
        cx, cy = x + 80, y + 48
        cerca = sorted(NUBE, key=lambda p: math.hypot(x + p[0] - cx, y + p[1] - cy))[:3]
        return [*[_linea(cx, cy, x + a, y + b, 2) for a, b, _ in cerca], *[marca(k, x + a, y + b, 6) for a, b, k in NUBE],
                f'<circle class="g-papel g-corte" cx="{cx}" cy="{cy}" r="8" fill="{PAPEL}" stroke="{TINTA}" stroke-width="2.5"/>']
    if cabeza == "svm":
        return [*[marca(k, x + a, y + b, 6) for a, b, k in NUBE],
                trazo(f"M{x + 88} {y + 4}C{x + 70} {y + 40} {x + 96} {y + 60} {x + 74} {y + 100}", 3, "g-corte", TINTA)]
    if cabeza == "arbol":
        return _mini_arbol(x + 82, y + 14, 1.15, (0, 1, 1, 0))
    if cabeza == "bosque":
        return [p for i, hojas in enumerate(((0, 1, 1, 0), (1, 0, 0, 1), (0, 0, 1, 1))) for p in _mini_arbol(x + 28 + i * 54, y + 30, 0.62, hojas)]
    return [p for i, (k, v) in enumerate(((0, 0.8), (1, 0.35), (2, 0.15))) for p in
            (marca(k, x + 22, y + 22 + i * 30, 7), caja(x + 40, y + 14 + i * 30, 104, 16, 3),
             f'<rect class="g-c{k}" x="{x + 40}" y="{y + 14 + i * 30}" width="{104 * v:.1f}" height="16" rx="3" fill="{color(k)}"/>')]


def _respuesta(clases: list[str], x: float, y: float, t: Textos) -> list[str]:
    visibles = clases if len(clases) <= MAX_CLASES else clases[:MAX_CLASES - 1]
    piezas = []
    for k, nombre in enumerate(visibles):
        piezas += [marca(k, x + 14, y + 16 + k * 25, 7), texto(x + 30, y + 21 + k * 25, nombre, 14, "start", True, maximo=16)]
    if len(visibles) < len(clases):
        piezas.append(texto(x + 30, y + 21 + len(visibles) * 25, t("esquema_mas", n=len(clases) - len(visibles)), 13, "start", suave=True))
    return piezas


# --- El dibujo entero ----------------------------------------------------------------------------

def _lineas(s: str, maximo: int) -> list[str]:
    lineas: list[str] = [""]
    for palabra in s.split():
        if lineas[-1] and len(lineas[-1]) + 1 + len(palabra) > maximo:
            lineas.append(palabra)
        else:
            lineas[-1] = f"{lineas[-1]} {palabra}".strip()
    return lineas


def _entero(n: int, t: Textos) -> str:
    return f"{n:,}".replace(",", "," if t.idioma == "en" else "\u202f")


def _tarjetas(d: Descripcion, t: Textos) -> list[tuple[str, str, list[str], object]]:
    """Clave, título, explicación y función que la dibuja."""
    rasgos = RASGOS.get(d.rasgos, "otro")
    cabeza = d.cabeza if d.cabeza in CABEZAS else "otro"
    lista = [("entrada", t("esquema_entrada"), t(f"esquema_entrada_{d.tipo}"), lambda x, y: _entrada(d.tipo, x, y, t)),
             ("preparar", t("esquema_preparar"), t(f"esquema_rasgos_{rasgos}"), lambda x, y: _preparar(rasgos, x, y, t))]
    if d.con_red:
        lista.append(("red", t("red_titulo"), t("esquema_red_previa" if d.previa else "esquema_red"),
                      lambda x, y: _mini_red(x, y, cabeza == "ninguna")))
    if cabeza != "ninguna":
        lista.append(("decidir", t(f"esquema_{cabeza}"), t(f"esquema_{cabeza}_texto"), lambda x, y: _decidir(cabeza, x, y)))
    lista.append(("respuesta", t("esquema_respuesta"), t("esquema_respuesta_texto"), lambda x, y: _respuesta(d.clases, x, y, t)))
    return lista


def esquema(d: Descripcion, t: Textos) -> str:
    tarjetas = _tarjetas(d, t)
    textos = [_lineas(explicacion, 27) for _, _, explicacion, _ in tarjetas]
    datos = [[t("esquema_dato", nombre=t(f"esquema_{clave}"), valor=_entero(v, t) if isinstance(v, int) else v)
              for clave, v in d.datos.get(tarjeta[0], [])] for tarjeta in tarjetas]
    titulos = [_lineas(titulo, 22) for _, titulo, _, _ in tarjetas]
    alto_titulo = 14 + 18 * max(map(len, titulos))
    alto = alto_titulo + ALTO_DIBUJO + 20 + max(16 * len(a) + (6 + 17 * len(b) if b else 0) for a, b in zip(textos, datos)) + 8
    piezas = []
    for i, (_, _, _, dibujar) in enumerate(tarjetas):
        x, y = MARGEN + i * (ANCHO_TARJETA + HUECO), MARGEN
        piezas.append(caja(x, y, ANCHO_TARJETA, alto, 12))
        piezas += [texto(x + ANCHO_TARJETA / 2, y + 24 + 18 * j, linea, 15, fuerte=True) for j, linea in enumerate(titulos[i])]
        piezas += dibujar(x + (ANCHO_TARJETA - 164) / 2, y + alto_titulo + 2)
        base = y + alto_titulo + ALTO_DIBUJO + 22
        piezas += [texto(x + 14, base + 16 * j, linea, 12.5, "start", suave=True) for j, linea in enumerate(textos[i])]
        base += 16 * len(textos[i]) + 6
        piezas += [texto(x + 14, base + 17 * j, linea, 13, "start", True) for j, linea in enumerate(datos[i])]
        if i:
            fx, fy = x - HUECO + 5, y + alto_titulo + ALTO_DIBUJO / 2
            piezas.append(trazo(f"M{fx} {fy}h{HUECO - 10}m-7 -6l7 6l-7 6", 2.5, "g-corte", TINTA))
    ancho, y = 2 * MARGEN + len(tarjetas) * (ANCHO_TARJETA + HUECO) - HUECO, MARGEN + alto
    if len(d.etapas) > 1:
        por_dentro, ancho_red, alto_red = _por_dentro(d, MARGEN, y + 22, t)
        piezas += por_dentro
        ancho, y = max(ancho, ancho_red), y + 22 + alto_red
    y += 22
    piezas.append(texto(MARGEN, y, t("esquema_teorico" if d.teorico else "esquema_nota"), 12.5, "start", suave=True))
    return svg(ancho, y + 14, piezas, t("esquema_titulo"), t("esquema_descripcion"))


# --- Por dentro de la red ------------------------------------------------------------------------

def _columna(n: int, x: float, medio: float, clases: bool) -> list[str]:
    """Capa de neuronas: hasta seis círculos y puntos suspensivos si hay más."""
    visibles = n if n <= 6 else 5
    filas = visibles + (n > 6)
    piezas = []
    for i in range(visibles):
        cy = medio + (i - (filas - 1) / 2) * 20
        piezas.append(marca(i, x, cy, 7) if clases else _punto(x, cy, 7))
    if n > 6:
        piezas.append(texto(x, medio + (visibles - (filas - 1) / 2) * 20 + 4, "…", 16, suave=True))
    return piezas


def _por_dentro(d: Descripcion, x0: float, y0: float, t: Textos) -> tuple[list[str], float, float]:
    """Cada etapa como un bloque: su cara es el tamaño de la imagen que sale y su fondo, cuántas imágenes."""
    lista, omitidas = d.etapas, 0
    if len(lista) > MAX_ETAPAS:
        omitidas = len(lista) - MAX_ETAPAS
        lista = lista[:MAX_ETAPAS - 4] + lista[-4:]
    mayor = max((max(e.forma[:2]) for e in lista if len(e.forma) == 3), default=1)
    medio, x = y0 + 104, x0 + 8
    piezas = [texto(x0, y0 + 14, t("esquema_por_dentro"), 15, "start", True)]
    for i, e in enumerate(lista):
        ultima = i == len(lista) - 1 and d.cabeza == "ninguna"
        rotulos = [" × ".join(_entero(v, t) for v in e.forma), t("esquema_capa_respuesta" if ultima else f"esquema_capa_{e.papel}")]
        if e.capas > 1:
            rotulos.append(t("esquema_dato", nombre=t("esquema_capas"), valor=e.capas))
        cuerpo = []
        if len(e.forma) == 3:
            # En el sonido, la primera medida es el tiempo: se dibuja en horizontal.
            alto, ancho = (e.forma[1], e.forma[0]) if d.tipo == "audio" else e.forma[:2]
            w, h = (max(96 * math.sqrt(v / mayor), 8) for v in (ancho, alto))
            fondo = 3 + 2.6 * math.log2(e.forma[2])
            total = w + fondo
        elif len(e.forma) == 2:
            w, h, fondo, total = 60, 96, 0, 60
        else:
            total = 14
        hueco = max(total, 7.0 * max(len(r) for r in rotulos), 60)
        cx = x + hueco / 2
        if len(e.forma) == 3:
            a, b, k = cx - total / 2, medio - h / 2 + fondo / 2, indice(5 if e.papel == "resumen" else 0)
            if e.papel == "entrada":
                k = 8
            cuerpo += [f'<path class="g-f{k} g-b{k}" d="M{a:.1f} {b:.1f}l{fondo:.1f} {-fondo:.1f}h{w:.1f}v{h:.1f}l{-fondo:.1f} {fondo:.1f}z" '
                       f'fill="{color(k)}" fill-opacity="0.45" stroke="{color(k)}"/>',
                       f'<rect class="g-c{k}" x="{a:.1f}" y="{b:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{color(k)}"/>']
        elif len(e.forma) == 2:
            cuerpo += _rejilla([(3 * f + 5 * c) % 7 for f in range(8) for c in range(5)], 5, cx - 30, medio - 48, 12)
        else:
            cuerpo += _columna(e.forma[0], cx, medio, ultima)
        piezas += cuerpo
        piezas += [texto(cx, medio + 78 + 16 * j, r, 12, fuerte=j == 0, suave=j > 0) for j, r in enumerate(rotulos)]
        x += hueco + 22
        if omitidas and i == MAX_ETAPAS - 5:
            piezas.append(texto(x + 4, medio + 4, "…", 20, suave=True))
            x += 30
        elif i < len(lista) - 1:
            piezas.append(trazo(f"M{x - 18:.1f} {medio:.1f}h13m-5 -4l5 4l-5 4", 2, "g-corte", TINTA))
    piezas.insert(0, f'<path class="g-linea" d="M{x0} {y0 - 8}h{x - x0 - 22:.1f}" stroke="{LINEA}" fill="none"/>')
    return piezas, x + 4, 104 + 78 + 34
