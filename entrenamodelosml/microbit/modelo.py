"""Árboles de decisión con números enteros para la micro:bit V2: código y límites.

La placa y la plataforma hacen la misma cuenta, sin decimales: cada árbol reparte 100 votos entre
las clases, se suman los de todos los árboles y gana la clase con más votos (la primera, si empatan).
"""

from __future__ import annotations

import json
from dataclasses import dataclass

VOTOS = 100                 # los que reparte cada árbol

# Memoria de programa, medida con el compilador de pxt-microbit 9.1.3. Un programa vacío con radio y
# micrófono deja libres 173 KB. El modelo deja sitio para el registro de datos y el programa del alumnado.
LIBRES = 173_000
AVISO_BYTES = 45_000
MAX_BYTES = 100_000
BYTES_ARBOL, BYTES_PREGUNTA, BYTES_SUMA = 16.1, 26.1, 42.3   # ajuste a 7 modelos, con error menor que 50 bytes


@dataclass
class ArbolEntero:
    """Un árbol en listas paralelas, como los de scikit-learn. En las hojas, `izq` vale -1."""

    izq: list[int]
    der: list[int]
    columna: list[int]
    umbral: list[int]           # se va por `izq` si x[columna] <= umbral
    votos: list[list[int]]      # por nodo, votos de cada clase (suman VOTOS); solo cuentan los de las hojas

    @property
    def preguntas(self) -> int:
        return sum(i >= 0 for i in self.izq)

    def hoja(self, fila) -> int:
        n = 0
        while self.izq[n] >= 0:
            n = self.izq[n] if fila[self.columna[n]] <= self.umbral[n] else self.der[n]
        return n


def repartir(valores, votos_arbol: int = VOTOS) -> list[int]:
    """Votos enteros proporcionales a `valores` que suman exactamente `votos_arbol` (método del resto mayor)."""
    total = float(sum(valores)) or 1.0
    exactos = [float(v) * votos_arbol / total for v in valores]
    votos = [int(e + 1e-9) for e in exactos]
    orden = sorted(range(len(votos)), key=lambda i: (votos[i] - exactos[i], i))
    for i in orden[:votos_arbol - sum(votos)]:
        votos[i] += 1
    return votos


def votar(arboles: list[ArbolEntero], fila) -> list[int]:
    return [sum(c) for c in zip(*(a.votos[a.hoja(fila)] for a in arboles))]


def codigo(arboles: list[ArbolEntero], clases: list[str], columnas: list[str], espacio: str = "modeloML") -> str:
    """Archivo TypeScript de MakeCode con el modelo: `modeloML.clases()` y `modeloML.votos(fila)`."""
    s = [f"namespace {espacio} {{", "    export function clases(): string[] {",
         f"        return {json.dumps(clases)}", "    }", ""]
    for k, a in enumerate(arboles):
        s.append(f"    function arbol{k + 1}(x: number[], v: number[]) {{")

        def nodo(n: int, nivel: int) -> None:
            margen = "    " * nivel
            if a.izq[n] < 0:
                s.extend(f"{margen}v[{c}] += {q}" for c, q in enumerate(a.votos[n]) if q)
                return
            s.append(f"{margen}if (x[{a.columna[n]}] <= {a.umbral[n]}) {{    // {columnas[a.columna[n]]}")
            nodo(a.izq[n], nivel + 1)
            s.append(f"{margen}}} else {{")
            nodo(a.der[n], nivel + 1)
            s.append(f"{margen}}}")

        nodo(0, 2)
        s.extend(["    }", ""])
    s.extend([f"    /** Votos de cada clase: cada árbol reparte {VOTOS}. */",
              "    export function votos(x: number[]): number[] {",
              f"        const v = [{', '.join('0' for _ in clases)}]"])
    s.extend(f"        arbol{k + 1}(x, v)" for k in range(len(arboles)))
    s.extend(["        return v", "    }", "}"])
    return "\n".join(s) + "\n"


def sumas(arboles: list[ArbolEntero]) -> int:
    """Instrucciones «v[c] += votos» que lleva el código: una por clase con votos en cada hoja."""
    return sum(1 for a in arboles for n, i in enumerate(a.izq) if i < 0 for q in a.votos[n] if q)


def bytes_estimados(arboles: list[ArbolEntero]) -> int:
    """Memoria de programa que ocupará el modelo en la placa."""
    return round(BYTES_ARBOL * len(arboles) + BYTES_PREGUNTA * sum(a.preguntas for a in arboles)
                 + BYTES_SUMA * sumas(arboles))
