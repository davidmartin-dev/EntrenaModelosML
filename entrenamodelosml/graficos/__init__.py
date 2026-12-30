"""Gráficos didácticos de los modelos entrenados, en SVG (ADR 0027).

Se dibujan en el servidor a partir del modelo portable, sin bibliotecas nuevas ni el código de los módulos:

- `lienzo`: piezas comunes (marcas de cada clase, textos, leyenda y tramas).
- `numeros`: árbol, bosque, red y mapa de zonas, y por dónde pasa una fila en cada dibujo.
- `otros`: palabras de cada clase, sonido medio de cada clase, y qué parte de una entrada decide.
- `esquema`: cómo está hecho cualquier modelo, aunque sea solo el teórico.
- `cache`: guarda los dibujos en la carpeta del modelo.

Un dibujo lleva los colores del tema claro como atributos (así se ve igual en cualquier programa) y una
clase CSS en cada pieza (`g-...`), con la que la web lo adapta al tema oscuro. Los atributos `data-*`
sirven para señalar el recorrido de un ejemplo sin volver a dibujar.
"""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from ..textos import IDIOMA_BASE, leer_textos

# Cambia con cada retoque de los dibujos, para que se rehagan los guardados.
VERSION = 1


@lru_cache(maxsize=1)
def _textos() -> dict[str, dict[str, str]]:
    return leer_textos(Path(__file__).parent)


class Textos:
    """Textos y números de los dibujos en un idioma."""

    def __init__(self, idioma: str):
        todos = _textos()
        self.idioma = idioma if idioma in todos else IDIOMA_BASE
        self._propios, self._base = todos.get(self.idioma, {}), todos[IDIOMA_BASE]

    def __call__(self, clave: str, **datos) -> str:
        return (self._propios.get(clave) or self._base[clave]).format(**datos)

    def numero(self, x: float, cifras: int = 4) -> str:
        """Número corto: como mucho `cifras` significativas, con la coma del idioma."""
        x = float(x)
        t = f"{x:.0f}" if abs(x) >= 10 ** (cifras - 1) else f"{x:.{cifras}g}"
        if "e" in t:
            t = f"{x:.6f}".rstrip("0").rstrip(".") if abs(x) >= 1e-6 or x == 0 else "0"
        t = "0" if t in ("-0", "") else t
        return t if self.idioma == "en" else t.replace(".", ",")

    def porcentaje(self, x: float) -> str:
        return f"{round(100 * float(x))} %" if self.idioma != "en" else f"{round(100 * float(x))}%"
