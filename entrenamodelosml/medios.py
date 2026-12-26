"""Normalización de los ejemplos que se suben al proyecto.

- Imágenes (Pillow): se giran según la orientación EXIF, se pasan a RGB, se reducen
  a 512 px como máximo y se guardan en JPEG sin metadatos (se elimina la ubicación
  GPS y el modelo de cámara). Se genera una miniatura de 160 px.
- Sonidos (ffmpeg): se convierten a WAV PCM de 16 bits, mono, 16 kHz, y se trocean
  en fragmentos de 1 segundo, que es lo que usan los modelos de audio. Con `por_palabras`, cada
  fragmento lleva una palabra en el centro.
- Textos: una frase por línea, sin espacios repetidos y con 1000 caracteres como máximo.
- Números: una fila de números por línea (CSV). Se aceptan como separador la coma, el punto y
  coma, el tabulador o los espacios; con punto y coma o tabulador, la coma puede ser la coma
  decimal («1,5;2»). Una primera línea con nombres se toma como nombres de las columnas.

La huella (SHA-256 del resultado normalizado) sirve para detectar duplicados.
"""

from __future__ import annotations

import csv
import hashlib
import io
import math
import os
import subprocess
import tempfile
import unicodedata
import wave
from dataclasses import dataclass

from PIL import Image, ImageOps, UnidentifiedImageError

LADO_MAX = 512
LADO_MINIATURA = 160
CALIDAD_JPEG = 90
FRECUENCIA = 16_000
MUESTRAS_POR_FRAGMENTO = FRECUENCIA  # 1 segundo
FRAGMENTO_MINIMO = FRECUENCIA // 4  # se descartan restos de menos de 0,25 s
SEPARACION_PALABRAS = 0.22  # segundos de silencio que separan dos palabras
PALABRA_MINIMA = 0.15  # lo que suena menos (un golpe, un clic) no es una palabra
DURACION_MAX_AUDIO = 120  # segundos que se leen de cada archivo
MAX_TEXTO = 1000

EXT_IMAGEN = {".jpg", ".jpeg", ".png", ".webp", ".gif", ".bmp"}
EXT_AUDIO = {".wav", ".ogg", ".oga", ".opus", ".webm", ".mp3", ".flac", ".m4a", ".mp4", ".aac"}
EXT_TEXTO = {".txt", ".csv"}
EXT_NUMEROS = {".csv", ".txt"}
EXTENSIONES = {"imagen": EXT_IMAGEN, "audio": EXT_AUDIO, "texto": EXT_TEXTO, "numeros": EXT_NUMEROS}
MAX_COLUMNAS = 256
MAX_NOMBRE_COLUMNA = 40

# Protección contra imágenes enormes (bombas de descompresión): 40 megapíxeles.
Image.MAX_IMAGE_PIXELS = 40_000_000


class ErrorMedio(Exception):
    """El archivo no se puede usar. `motivo` es una clave de /locales (sin el prefijo error.)."""

    def __init__(self, motivo: str):
        super().__init__(motivo)
        self.motivo = motivo


@dataclass
class Normalizado:
    contenido: bytes
    extension: str
    huella: str
    ancho: int | None = None
    alto: int | None = None
    duracion: float | None = None
    texto: str | None = None
    miniatura: bytes | None = None
    valores: list[float] | None = None


def huella(datos: bytes) -> str:
    return hashlib.sha256(datos).hexdigest()


def normalizar_imagen(datos: bytes) -> Normalizado:
    try:
        with Image.open(io.BytesIO(datos)) as original:
            original.seek(0)  # primer fotograma de un GIF animado
            img = ImageOps.exif_transpose(original)
            if img.mode in ("RGBA", "LA", "P"):
                img = img.convert("RGBA")
                fondo = Image.new("RGB", img.size, (255, 255, 255))
                fondo.paste(img, mask=img.getchannel("A"))
                img = fondo
            else:
                img = img.convert("RGB")
    except Image.DecompressionBombError:
        raise ErrorMedio("imagen_demasiado_grande") from None
    except (UnidentifiedImageError, OSError, ValueError, SyntaxError):
        raise ErrorMedio("archivo_no_valido") from None
    img.thumbnail((LADO_MAX, LADO_MAX), Image.Resampling.LANCZOS)
    salida = io.BytesIO()
    img.save(salida, "JPEG", quality=CALIDAD_JPEG, optimize=True)
    contenido = salida.getvalue()
    mini = img.copy()
    mini.thumbnail((LADO_MINIATURA, LADO_MINIATURA), Image.Resampling.LANCZOS)
    salida_mini = io.BytesIO()
    mini.save(salida_mini, "JPEG", quality=80)
    return Normalizado(contenido, ".jpg", huella(contenido), ancho=img.width, alto=img.height,
                       miniatura=salida_mini.getvalue())


def _wav(pcm: bytes) -> bytes:
    salida = io.BytesIO()
    with wave.open(salida, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(FRECUENCIA)
        w.writeframes(pcm)
    return salida.getvalue()


def separar_palabras(pcm: bytes) -> list[bytes]:
    """Un segundo por cada palabra de una grabación con silencios entre ellas, con la palabra centrada."""
    import numpy as np

    x = np.frombuffer(pcm[:len(pcm) // 2 * 2], "<i2").astype(np.float32) / 32768
    paso, ancho = FRECUENCIA // 100, FRECUENCIA * 3 // 100
    # Sin graves (golpes en la mesa, zumbidos) ni agudos (respiración, chasquidos).
    voz = np.convolve(np.diff(x, prepend=x[:1]), np.ones(4) / 4, "same")
    energia = np.convolve(voz ** 2, np.ones(ancho) / ancho, "same")[::paso]
    nivel = 10 * np.log10(energia + 1e-10)
    ruido, pico = np.percentile(nivel, 20), np.percentile(nivel, 98)
    if pico - ruido < 10:
        return []
    suena = np.flatnonzero(nivel > ruido + 0.35 * (pico - ruido))
    grupos = np.split(suena, np.flatnonzero(np.diff(suena) > SEPARACION_PALABRAS * 100) + 1)
    trozos = [(int(g[0]) * paso, (int(g[-1]) + 1) * paso) for g in grupos
              if len(g) and g[-1] + 1 - g[0] >= PALABRA_MINIMA * 100 and nivel[g].max() > pico - 15]
    salida = []
    for i, (desde, hasta) in enumerate(trozos):
        # Alrededor se deja lo que hay hasta la mitad del silencio, para que no entre la palabra de al lado.
        izq = (trozos[i - 1][1] + desde) // 2 if i else 0
        der = (hasta + trozos[i + 1][0]) // 2 if i + 1 < len(trozos) else len(x)
        inicio = (desde + hasta) // 2 - MUESTRAS_POR_FRAGMENTO // 2
        a, b = max(izq, inicio), min(der, inicio + MUESTRAS_POR_FRAGMENTO)
        salida.append((b"\0\0" * (a - inicio) + pcm[a * 2:b * 2]).ljust(MUESTRAS_POR_FRAGMENTO * 2, b"\0"))
    return salida


def normalizar_audio(datos: bytes, extension: str = "", por_palabras: bool = False) -> list[Normalizado]:
    """Devuelve un ejemplo por cada segundo de audio, o por cada palabra."""
    # ffmpeg necesita un archivo (algunos formatos, como .m4a, no se pueden leer por tubería).
    with tempfile.NamedTemporaryFile(suffix=extension or ".bin") as tmp:
        tmp.write(datos)
        tmp.flush()
        try:
            r = subprocess.run(
                ["ffmpeg", "-nostdin", "-hide_banner", "-loglevel", "error", "-i", tmp.name,
                 "-t", str(DURACION_MAX_AUDIO), "-vn", "-ac", "1", "-ar", str(FRECUENCIA),
                 "-f", "s16le", "-acodec", "pcm_s16le", "pipe:1"],
                capture_output=True, timeout=120, check=False)
        except FileNotFoundError:
            raise ErrorMedio("falta_ffmpeg") from None
        except subprocess.TimeoutExpired:
            raise ErrorMedio("archivo_no_valido") from None
    pcm = r.stdout
    if r.returncode != 0 or len(pcm) < FRAGMENTO_MINIMO * 2:
        raise ErrorMedio("archivo_no_valido" if r.returncode != 0 else "audio_demasiado_corto")
    tam = MUESTRAS_POR_FRAGMENTO * 2
    if por_palabras:
        trozos = separar_palabras(pcm)
        if not trozos:
            raise ErrorMedio("sin_palabras")
        return [Normalizado(_wav(x), ".wav", huella(x), duracion=1.0) for x in trozos]
    fragmentos = []
    for inicio in range(0, len(pcm), tam):
        trozo = pcm[inicio:inicio + tam]
        if len(trozo) < FRAGMENTO_MINIMO * 2:
            break
        trozo = trozo.ljust(tam, b"\0")  # el último se completa con silencio
        contenido = _wav(trozo)
        fragmentos.append(Normalizado(contenido, ".wav", huella(trozo), duracion=1.0))
    return fragmentos


def limpiar_frase(linea: str) -> str:
    return " ".join(unicodedata.normalize("NFC", linea).split())[:MAX_TEXTO]


def normalizar_frases(texto: str) -> list[Normalizado]:
    """Una frase por línea. Las líneas vacías se ignoran."""
    salida = []
    for linea in texto.replace("\r\n", "\n").split("\n"):
        frase = limpiar_frase(linea)
        if not frase:
            continue
        contenido = frase.encode("utf-8")
        salida.append(Normalizado(contenido, ".txt", huella(frase.casefold().encode("utf-8")), texto=frase))
    return salida


def decodificar_texto(datos: bytes) -> str:
    for codificacion in ("utf-8-sig", "cp1252"):
        try:
            return datos.decode(codificacion)
        except UnicodeDecodeError:
            continue
    raise ErrorMedio("archivo_no_valido")


# --- Números -----------------------------------------------------------------------------

def _separar(linea: str) -> list[str]:
    if ";" in linea:
        return [c.strip().replace(",", ".") for c in linea.split(";")]
    if "\t" in linea:
        return [c.strip().replace(",", ".") for c in linea.split("\t")]
    if "," in linea:
        return [c.strip() for c in linea.split(",")]
    return linea.split()


def _numero(celda: str) -> float | None:
    try:
        v = float(celda)
    except ValueError:
        return None
    return v if math.isfinite(v) else None


def formato_fila(valores: list[float]) -> str:
    """Forma canónica de una fila: «1.5,2,-0.25» (hasta 10 cifras significativas)."""
    return ",".join(f"{v:.10g}" for v in valores)


def leer_fila(linea: str) -> list[float] | None:
    """Números de una línea, o None si alguna celda no es un número."""
    celdas = [c for c in _separar(linea.strip().strip("\ufeff"))]
    if not celdas or any(c == "" for c in celdas):
        return None
    valores = [_numero(c) for c in celdas]
    return None if any(v is None for v in valores) else valores


@dataclass
class Filas:
    filas: list[Normalizado]
    cabecera: list[str] | None          # nombres de las columnas, si la primera línea los traía
    rechazadas: list[tuple[str, str]]   # (línea, motivo)


def normalizar_filas(texto: str) -> Filas:
    """Una fila de números por línea. Las líneas vacías se ignoran; la primera puede traer los
    nombres de las columnas."""
    salida, rechazadas, cabecera = [], [], None
    lineas = [ln for ln in texto.replace("\r\n", "\n").replace("\r", "\n").split("\n") if ln.strip()]
    for i, linea in enumerate(lineas):
        valores = leer_fila(linea)
        if valores is None:
            celdas = _separar(linea.strip().strip("\ufeff"))
            if i == 0 and celdas and all(c and _numero(c) is None for c in celdas):
                cabecera = [limpiar_frase(c.strip('"'))[:MAX_NOMBRE_COLUMNA] for c in celdas]
            else:
                rechazadas.append((linea.strip()[:40], "fila_no_valida"))
            continue
        if len(valores) > MAX_COLUMNAS:
            rechazadas.append((linea.strip()[:40], "demasiadas_columnas"))
            continue
        salida.append(_fila_numeros(valores))
    return Filas(salida, cabecera, rechazadas)


# Cabeceras que indican que una columna lleva la clase de cada fila.
COLUMNA_CLASE = {"clase", "class", "classe", "klasse", "klasea", "etiqueta", "label"}


@dataclass
class FilasConClase:
    cabecera: list[str]                          # columnas de números, sin la de la clase
    por_clase: dict[str, list[Normalizado]]      # nombre de la clase tal como viene en el archivo
    rechazadas: list[tuple[str, str]]


def _fila_numeros(valores: list[float]) -> Normalizado:
    fila = formato_fila(valores)
    return Normalizado(fila.encode("ascii"), ".csv", huella(fila.encode("ascii")), texto=fila, valores=valores)


def separar_por_clase(texto: str, columnas: list[str] | None = None) -> FilasConClase | None:
    """Lee un CSV con una columna «clase» (el registro de una micro:bit o una hoja de cálculo).

    Devuelve None si no la tiene, o si `columnas` (las del proyecto) ya incluye una con ese nombre:
    entonces es una columna de números más. La cabecera puede no ser la primera línea y puede
    repetirse: la consola de MakeCode escribe una en cada grabación.
    """
    propias = {c.casefold() for c in columnas or []}
    lineas = [ln.strip().strip("\ufeff") for ln in texto.replace("\r\n", "\n").replace("\r", "\n").split("\n")]
    lineas = [ln for ln in lineas if ln]
    cabecera = None
    for inicio, linea in enumerate(lineas):
        separador = next((x for x in ";\t," if x in linea), None)
        if separador is None:
            continue
        celdas = [limpiar_frase(c) for c in next(csv.reader([linea], delimiter=separador))]
        lugar = next((i for i, c in enumerate(celdas) if c.casefold() in COLUMNA_CLASE - propias), None)
        if lugar is not None and all(c and _numero(c) is None for c in celdas):
            cabecera = celdas
            break
    if cabecera is None:
        return None
    r = FilasConClase([c[:MAX_NOMBRE_COLUMNA] for i, c in enumerate(cabecera) if i != lugar], {},
                      [(ln[:40], "fila_no_valida") for ln in lineas[:inicio]])
    if len(r.cabecera) > MAX_COLUMNAS:
        raise ErrorMedio("demasiadas_columnas")
    for linea in lineas[inicio + 1:]:
        celdas = [limpiar_frase(c) for c in next(csv.reader([linea], delimiter=separador))]
        if celdas == cabecera or not any(celdas):
            continue
        clase = celdas.pop(lugar) if len(celdas) == len(cabecera) else ""
        if separador != ",":
            celdas = [c.replace(",", ".") for c in celdas]
        valores = [_numero(c) for c in celdas]
        if not clase or any(v is None for v in valores):
            r.rechazadas.append((linea[:40], "fila_no_valida"))
            continue
        r.por_clase.setdefault(clase, []).append(_fila_numeros(valores))
    return r


def normalizar(tipo: str, nombre: str, datos: bytes, por_palabras: bool = False) -> list[Normalizado]:
    """Normaliza un archivo según el tipo de proyecto. Puede devolver varios ejemplos."""
    extension = os.path.splitext(nombre)[1].lower()
    if extension not in EXTENSIONES[tipo]:
        raise ErrorMedio("tipo_de_archivo")
    if tipo == "imagen":
        return [normalizar_imagen(datos)]
    if tipo == "audio":
        return normalizar_audio(datos, extension, por_palabras)
    if tipo == "numeros":
        raise ValueError("los números se normalizan con normalizar_filas()")
    return normalizar_frases(decodificar_texto(datos))
