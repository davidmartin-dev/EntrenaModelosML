#!/usr/bin/env python3
"""{{enviar.titulo}}

{{enviar.uso}}
    python enviar.py PUERTO {{enviar.archivos}}

{{enviar.requisitos}}
"""

import argparse
import sys
import time
import wave

TIPO = "{{=tipo}}"
LADO = {{=lado}}
CANALES = {{=canales}}
FS = 16000
CLASES = {{=clases_py}}


def imagen(ruta):
    """{{enviar.doc_imagen}}"""
    from PIL import Image, ImageOps
    img = Image.open(ruta).convert("L" if CANALES == 1 else "RGB")
    return ImageOps.fit(img, (LADO, LADO)).tobytes()


def sonido(ruta):
    """{{enviar.doc_sonido}}"""
    import numpy as np
    with wave.open(ruta, "rb") as w:
        canales, ancho, frecuencia = w.getnchannels(), w.getsampwidth(), w.getframerate()
        datos = w.readframes(w.getnframes())
    if ancho == 2:
        x = np.frombuffer(datos, dtype="<i2").astype(np.float32) / 32768.0
    elif ancho == 1:
        x = (np.frombuffer(datos, dtype="u1").astype(np.float32) - 128) / 128.0
    else:
        x = np.frombuffer(datos, dtype="<i4").astype(np.float32) / 2147483648.0
    if canales > 1:
        x = x.reshape(-1, canales).mean(1)
    if frecuencia != FS:
        t = np.arange(int(len(x) * FS / frecuencia)) * frecuencia / FS
        x = np.interp(t, np.arange(len(x)), x).astype(np.float32)
    x = np.pad(x[:FS], (0, max(0, FS - len(x))))
    return np.clip(np.round(x * 32768.0), -32768, 32767).astype("<i2").tobytes()


def esperar_resultado(puerto, segundos=20):
    fin = time.time() + segundos
    while time.time() < fin:
        linea = puerto.readline().decode("utf-8", "replace").rstrip()
        if not linea:
            continue
        if linea.startswith("#RESULTADO"):
            partes = linea.split()
            return int(partes[1]), [float(v) for v in partes[2:]]
        if linea.startswith("#ERROR"):
            raise RuntimeError(linea[7:])
        print("   ", linea)          # {{enviar.eco}}
    raise TimeoutError("{{enviar.sin_respuesta}}")


def main():
    p = argparse.ArgumentParser(description="{{enviar.titulo}}")
    p.add_argument("puerto", help="{{enviar.ayuda_puerto}}")
    p.add_argument("archivos", nargs="+", help="{{enviar.ayuda_archivos}}")
    a = p.parse_args()
    try:
        import serial
    except ImportError:
        sys.exit("{{enviar.falta_pyserial}}")
    puerto = serial.Serial(a.puerto, 115200, timeout=1)
    time.sleep(2.5)                     # {{enviar.reinicio}}
    puerto.reset_input_buffer()
    for archivo in a.archivos:
        datos = sonido(archivo) if TIPO == "audio" else imagen(archivo)
        orden = "#AUD" if TIPO == "audio" else "#IMG"
        puerto.write(f"{orden} {len(datos)}\n".encode() + datos)
        clase, prob = esperar_resultado(puerto)
        print(f"{archivo}: {CLASES[clase]} ({prob[clase] * 100:.1f} %)")
        for c, v in zip(CLASES, prob):
            print(f"    {c}: {v * 100:.1f} %")


if __name__ == "__main__":
    main()
