#!/usr/bin/env python3
"""{{enviar.titulo}}

{{enviar.uso}}
    python enviar.py PUERTO {{enviar.archivos}}
    python enviar.py PUERTO --texto "{{enviar.ejemplo_texto}}"
    python enviar.py PUERTO --texto "1.5, 2, 3"   ({{enviar.ejemplo_numeros}})

{{enviar.requisitos}}
"""

import argparse
import sys
import time
import wave

TIPO = "{{=tipo}}"
LADO = {{=lado}}
GRIS = {{=gris}}
CLASES = {{=clases}}
FS = 16000


def imagen(ruta):
    """{{enviar.doc_imagen}}"""
    from PIL import Image, ImageOps
    img = Image.open(ruta).convert("L" if GRIS else "RGB")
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
    raise TimeoutError("{{enviar.sin_respuesta}}")


def main():
    p = argparse.ArgumentParser(description="{{enviar.titulo}}")
    p.add_argument("puerto", help="{{enviar.ayuda_puerto}}")
    p.add_argument("archivos", nargs="*", help="{{enviar.ayuda_archivos}}")
    p.add_argument("--texto", action="append", default=[], help="{{enviar.ayuda_texto}}")
    a = p.parse_args()
    try:
        import serial
    except ImportError:
        sys.exit("{{enviar.falta_pyserial}}")
    puerto = serial.Serial(a.puerto, 115200, timeout=1)
    time.sleep(2.5)                     # {{enviar.reinicio}}
    puerto.reset_input_buffer()
    peticiones = [(f, None) for f in a.archivos] + [(None, t) for t in a.texto]
    if not peticiones:
        p.error("{{enviar.nada}}")
    for archivo, texto in peticiones:
        if TIPO == "numeros":
            filas = [texto] if texto is not None else filas_csv(archivo)
            for fila in filas:
                puerto.write(b"#NUM " + fila.encode("utf-8") + b"\n")
                clase, prob = esperar_resultado(puerto)
                mostrar(fila, clase, prob)
            continue
        if texto is not None:
            puerto.write(b"#TXT " + texto.replace("\n", " ").encode("utf-8") + b"\n")
            nombre = texto
        elif TIPO == "imagen":
            datos = imagen(archivo)
            puerto.write(f"#IMG {len(datos)}\n".encode() + datos)
            nombre = archivo
        elif TIPO == "audio":
            datos = sonido(archivo)
            puerto.write(f"#AUD {len(datos)}\n".encode() + datos)
            nombre = archivo
        else:
            with open(archivo, encoding="utf-8") as f:
                texto = f.read().replace("\n", " ")
            puerto.write(b"#TXT " + texto.encode("utf-8") + b"\n")
            nombre = archivo
        clase, prob = esperar_resultado(puerto)
        mostrar(nombre, clase, prob)


def mostrar(nombre, clase, prob):
    print(f"{nombre}: {CLASES[clase]} ({prob[clase] * 100:.1f} %)")
    for c, v in zip(CLASES, prob):
        print(f"    {c}: {v * 100:.1f} %")


def filas_csv(ruta):
    """{{enviar.doc_csv}}"""
    with open(ruta, encoding="utf-8-sig") as f:
        lineas = [x.strip() for x in f if x.strip()]
    def es_numero(c):
        try:
            float(c.replace(",", "."))
            return True
        except ValueError:
            return False
    if lineas and not all(es_numero(c) for c in lineas[0].replace(";", ",").replace("\t", ",").split(",") if c.strip()):
        lineas = lineas[1:]             # {{enviar.cabecera}}
    return lineas


if __name__ == "__main__":
    main()
