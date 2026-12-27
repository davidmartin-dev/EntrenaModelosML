"""Piezas comunes de los dibujos: colores, marcas, textos y leyenda.

Cada clase se distingue por el color y también por la forma de su marca. Los ocho colores son una paleta
comprobada para daltonismo en los dos temas (los tres primeros, también cuando se mezclan en un mapa); a
partir de la novena clase todas comparten el gris y se distinguen por su nombre escrito.
"""

from __future__ import annotations

import math
from html import escape

COLORES = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"]
COLOR_RESTO = "#8a8f8c"
TINTA, TINTA_SUAVE, LINEA, PAPEL, CAJA = "#1d2321", "#55615c", "#aeb8b3", "#ffffff", "#f3f6f4"
LETRA = "system-ui, -apple-system, 'Segoe UI', Roboto, Ubuntu, sans-serif"


def _mezcla(color: str, parte: float) -> str:
    """Color aclarado hacia el papel blanco."""
    return "#" + "".join(f"{round(int(color[i:i + 2], 16) * parte + 255 * (1 - parte)):02x}" for i in (1, 3, 5))


FONDOS = [_mezcla(c, 0.24) for c in COLORES]
FONDO_RESTO = _mezcla(COLOR_RESTO, 0.24)


def indice(clase: int) -> int:
    """Número de color de la clase: del 0 al 7, y 8 para todas las demás."""
    return min(int(clase), len(COLORES))


def color(clase: int) -> str:
    return (COLORES + [COLOR_RESTO])[indice(clase)]


def fondo(clase: int) -> str:
    return (FONDOS + [FONDO_RESTO])[indice(clase)]


def recortar(texto: str, maximo: int) -> str:
    texto = str(texto)
    return texto if len(texto) <= maximo else texto[:max(maximo - 1, 1)].rstrip() + "…"


def _poligono(x: float, y: float, r: float, n: int, giro: float) -> str:
    puntos = [(x + r * math.cos(giro + 2 * math.pi * i / n), y + r * math.sin(giro + 2 * math.pi * i / n)) for i in range(n)]
    return "M" + "L".join(f"{a:.1f} {b:.1f}" for a, b in puntos) + "z"


def _cruz(x: float, y: float, r: float, giro: bool) -> str:
    a, b = r * 1.1, r * 0.42
    p = [(-b, -a), (b, -a), (b, -b), (a, -b), (a, b), (b, b), (b, a), (-b, a), (-b, b), (-a, b), (-a, -b), (-b, -b)]
    if giro:
        c = math.sqrt(0.5)
        p = [(c * (u - v), c * (u + v)) for u, v in p]
    return "M" + "L".join(f"{x + u:.1f} {y + v:.1f}" for u, v in p) + "z"


def forma(clase: int, x: float, y: float, r: float) -> str:
    """Trazado de la marca de la clase, todas con un tamaño parecido a la vista."""
    k = indice(clase)
    if k == 1:
        return _poligono(x, y, r * 1.25, 4, math.pi / 4)
    if k == 2:
        return _poligono(x, y + r * 0.2, r * 1.35, 3, -math.pi / 2)
    if k == 3:
        return _poligono(x, y, r * 1.3, 4, 0)
    if k == 4:
        return _poligono(x, y - r * 0.2, r * 1.35, 3, math.pi / 2)
    if k in (5, 6):
        return _cruz(x, y, r, k == 6)
    if k == 7:
        return _poligono(x, y, r * 1.15, 6, 0)
    return f"M{x - r:.1f} {y:.1f}a{r:.1f} {r:.1f} 0 1 0 {2 * r:.1f} 0a{r:.1f} {r:.1f} 0 1 0 {-2 * r:.1f} 0z"


def marca(clase: int, x: float, y: float, r: float = 5, datos: str = "", aro: bool = False, titulo: str = "") -> str:
    borde = f' stroke="{PAPEL}" stroke-width="1.5"' if aro else ""
    dentro = f"<title>{escape(titulo)}</title>" if titulo else ""
    return (f'<path class="g-c{indice(clase)}{" g-aro" if aro else ""}" d="{forma(clase, x, y, r)}" fill="{color(clase)}"'
            f'{borde}{" " + datos if datos else ""}>{dentro}</path>')


def texto(x: float, y: float, s: str, tam: float = 14, ancla: str = "middle", fuerte: bool = False, suave: bool = False,
          maximo: int | None = None, extra: str = "") -> str:
    completo = str(s)
    corto = completo if maximo is None else recortar(completo, maximo)
    titulo = f"<title>{escape(completo)}</title>" if corto != completo else ""
    return (f'<text class="{"g-suave" if suave else "g-tinta"}" x="{x:.1f}" y="{y:.1f}" font-size="{tam:g}" text-anchor="{ancla}"'
            f' fill="{TINTA_SUAVE if suave else TINTA}"{" font-weight=" + chr(34) + "600" + chr(34) if fuerte else ""}'
            f'{" " + extra if extra else ""}>{titulo}{escape(corto)}</text>')


def trazo(d: str, ancho: float = 1.5, clase: str = "g-linea", tono: str = LINEA, extra: str = "") -> str:
    return (f'<path class="{clase}" d="{d}" fill="none" stroke="{tono}" stroke-width="{ancho:.1f}"'
            f'{" " + extra if extra else ""}/>')


def caja(x: float, y: float, ancho: float, alto: float, radio: float = 10, clase: str = "g-caja", relleno: str = CAJA,
         borde: str = LINEA, extra: str = "") -> str:
    return (f'<rect class="{clase}" x="{x:.1f}" y="{y:.1f}" width="{ancho:.1f}" height="{alto:.1f}" rx="{radio:g}" fill="{relleno}"'
            f' stroke="{borde}" stroke-width="1.5"{" " + extra if extra else ""}/>')


def leyenda(clases: list[str], x: float, y: float, ancho: float, presentes=None, resto: str = "") -> tuple[list[str], float]:
    """Marca y nombre de cada clase, en las líneas que hagan falta. Devuelve las piezas y el alto usado."""
    piezas, cx, cy = [], x, y
    lista = [(i, c) for i, c in enumerate(clases) if presentes is None or i in presentes]
    propias = [(i, c) for i, c in lista if i < len(COLORES)]
    if len(propias) < len(lista):
        propias.append((len(COLORES), resto))
    for i, nombre in propias:
        largo = 26 + 7.6 * min(len(nombre), 24)
        if cx > x and cx + largo > x + ancho:
            cx, cy = x, cy + 22
        piezas += [marca(i, cx + 7, cy - 5, 5.5), texto(cx + 18, cy, nombre, 13, "start", maximo=24)]
        cx += largo
    return piezas, cy - y + 22


def svg(ancho: float, alto: float, cuerpo: list[str], titulo: str, descripcion: str) -> str:
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {ancho:.0f} {alto:.0f}" width="{ancho:.0f}" height="{alto:.0f}"'
            f' role="img" font-family="{LETRA}"><title>{escape(titulo)}</title><desc>{escape(descripcion)}</desc>'
            f'<rect class="g-papel" width="100%" height="100%" fill="{PAPEL}"/>{"".join(cuerpo)}</svg>')
