# {{ej_cabecera}}
# {{ej_texto_uso}}
import sys

import {{=nombre}}

if len(sys.argv) > 1:
    frases = [" ".join(sys.argv[1:])]
else:
    frases = None

while True:
    frase = frases.pop() if frases else input("{{ej_texto_pide}} ")
    if not frase:
        break
    clase, confianza, confianzas = {{=nombre}}.predecir(frase)
    print(f"{{ej_resultado}}: {clase} ({confianza:.0%})")
    if frases is not None:
        break
