# Medir movimientos con un acelerómetro MPU6050 y MicroPython (ESP32 o Raspberry Pi Pico).
#
# Cada segundo toma 50 medidas y escribe una fila con los mismos 5 números que el conjunto de ejemplo:
#   media_x, media_y, media_z   media de cada eje en m/s² (la gravedad cae sobre z si estás de pie)
#   variacion                   desviación típica del módulo de la aceleración
#   pico                        máximo del módulo de la aceleración
#
# Uso, en Thonny: abre este archivo, pulsa Ejecutar y haz el movimiento. Copia las filas de la consola
# y pégalas en la clase de ese movimiento en EntrenaModelosML (o guárdalas en un .csv). Para parar, Stop.
#
# Conexiones del MPU6050: VCC a 3V3, GND a GND, SDA y SCL a los pines de abajo.
import math
import time

from machine import I2C, Pin

I2C_BUS = I2C(0, scl=Pin(22), sda=Pin(21))   # ESP32. Raspberry Pi Pico: I2C(0, scl=Pin(1), sda=Pin(0))
DIRECCION = 0x68                              # 0x69 si el pin AD0 del MPU6050 está a 3V3
MEDIDAS = 50                                  # 50 medidas cada 20 ms = 1 segundo
G = 9.81

I2C_BUS.writeto_mem(DIRECCION, 0x6B, b"\x00")    # despierta el MPU6050 (arranca dormido)


def aceleracion():
    """Aceleración de los tres ejes en m/s² (escala de ±2 g, la de fábrica)."""
    d = I2C_BUS.readfrom_mem(DIRECCION, 0x3B, 6)
    ejes = []
    for i in range(3):
        v = (d[2 * i] << 8) | d[2 * i + 1]
        ejes.append((v - 65536 if v > 32767 else v) / 16384 * G)
    return ejes


def leer_sensores():
    """Una fila: [media_x, media_y, media_z, variacion, pico]. Tarda 1 segundo."""
    suma = [0.0, 0.0, 0.0]
    modulos = []
    for _ in range(MEDIDAS):
        x, y, z = aceleracion()
        suma[0] += x
        suma[1] += y
        suma[2] += z
        modulos.append(math.sqrt(x * x + y * y + z * z))
        time.sleep_ms(20)
    media = sum(modulos) / MEDIDAS
    variacion = math.sqrt(sum((m - media) ** 2 for m in modulos) / MEDIDAS)
    return [suma[0] / MEDIDAS, suma[1] / MEDIDAS, suma[2] / MEDIDAS, variacion, max(modulos)]


if __name__ == "__main__":
    print("media_x,media_y,media_z,variacion,pico")
    while True:
        print(",".join("%.3f" % v for v in leer_sensores()))
