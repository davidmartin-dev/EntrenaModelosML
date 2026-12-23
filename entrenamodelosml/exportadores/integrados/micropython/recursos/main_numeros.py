# {{main.titulo}}
# {{main.numeros_uso}}
# {{main.columnas}}: {{=columnas}}
import sys
import time

import {{=nombre}} as modelo


def leer_linea(pregunta):
    # sys.stdin y no input(): input() de MicroPython se salta las tildes y la ñ.
    print(pregunta, end="")
    linea = sys.stdin.readline()
    return linea.strip() if linea else None      # None: se acabó la entrada

# --- {{main.sensores_titulo}} ---------------------------------------------------------------
# {{main.sensores_explicacion}}
#
# from machine import I2C, Pin
# i2c = I2C(0, scl=Pin(22), sda=Pin(21))       # ESP32. Pico: I2C(0, scl=Pin(1), sda=Pin(0))
# i2c.writeto_mem(0x68, 0x6B, b"\x00")          # {{main.despertar}}
#
# def leer_sensores():
#     suma = [0.0, 0.0, 0.0]
#     for _ in range(20):                         # {{main.muestras}}
#         d = i2c.readfrom_mem(0x68, 0x3B, 6)
#         for eje in range(3):
#             v = (d[2 * eje] << 8) | d[2 * eje + 1]
#             v = v - 65536 if v > 32767 else v
#             suma[eje] += v / 16384 * 9.81       # m/s²
#         time.sleep_ms(50)
#     return [s / 20 for s in suma]

leer_sensores = None                              # {{main.sin_sensores}}

print("{{main.listo}}", modelo.CLASES)
while True:
    if leer_sensores:
        fila = leer_sensores()
    else:
        fila = leer_linea("{{main.pide_fila}} ")
        if fila is None:
            break
        if not fila:
            continue
    try:
        inicio = time.ticks_us()
        clase, confianza, confianzas = modelo.predecir(fila)
        us = time.ticks_diff(time.ticks_us(), inicio)
        print("{{main.clase}}: %s (%d %%), %.2f ms" % (clase, round(confianza * 100), us / 1000))
    except ValueError as error:
        print("{{main.fila_no_valida}}", error)
