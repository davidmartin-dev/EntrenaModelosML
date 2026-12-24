# {{main.titulo}}
# {{main.texto_uso}}
import sys
import time

import {{=nombre}} as modelo


def leer_linea(pregunta):
    # sys.stdin y no input(): input() de MicroPython se salta las tildes y la ñ.
    print(pregunta, end="")
    linea = sys.stdin.readline()
    return linea.strip() if linea else None      # None: se acabó la entrada

print("{{main.listo}}", modelo.CLASES)
while True:
    frase = leer_linea("{{main.pide_frase}} ")
    if frase is None:
        break
    if not frase:
        continue
    inicio = time.ticks_us()
    clase, confianza, confianzas = modelo.predecir(frase)
    us = time.ticks_diff(time.ticks_us(), inicio)
    print("{{main.clase}}: %s (%d %%), %.2f ms" % (clase, round(confianza * 100), us / 1000))
