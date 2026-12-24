# {{ej_cabecera}}
# {{ej_numeros_uso}}
# {{ej_numeros_columnas}}: {{=columnas}}
import sys

import {{=nombre}}


def filas_csv(ruta):
    """{{ej_numeros_csv}}"""
    with open(ruta, encoding="utf-8-sig") as f:
        lineas = [x.strip() for x in f if x.strip()]
    try:
        {{=nombre}}.probabilidades(lineas[0])
    except (ValueError, IndexError):
        lineas = lineas[1:]
    return lineas


if len(sys.argv) > 1:
    argumento = " ".join(sys.argv[1:])
    filas = filas_csv(argumento) if argumento.lower().endswith((".csv", ".txt")) else [argumento]
else:
    filas = None

while True:
    fila = filas.pop(0) if filas else (None if filas is not None else input("{{ej_numeros_pide}} "))
    if not fila:
        break
    try:
        clase, confianza, confianzas = {{=nombre}}.predecir(fila)
        print(f"{fila}  ->  {{ej_resultado}}: {clase} ({confianza:.0%})")
    except ValueError as error:
        print(f"{fila}  ->  {error}")
