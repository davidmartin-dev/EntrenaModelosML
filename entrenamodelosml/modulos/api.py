"""Interfaz que usan los módulos de algoritmos (versión 1).

Un módulo es una carpeta con ``manifest.toml`` y ``modulo.py``. ``modulo.py`` define
una clase ``Modulo`` que hereda de :class:`Algoritmo`::

    from entrenamodelosml.modulos.api import Algoritmo, Datos, Control

    class Modulo(Algoritmo):
        def entrenar(self, datos, parametros, control, salida, punto):
            ...                      # aprender con datos.ejemplos
            if control.paso(i / n, "Época 3 de 10") == "pausar":
                ...                  # guardar el punto de control en `punto`
                return control.pausado()
            ...                      # guardar el modelo en `salida`
            return {"exactitud": 0.9, ...}

        def predecir(self, carpeta, entradas):
            return [[0.1, 0.9], ...]  # probabilidades por clase

Para que el modelo se pueda descargar (TurboWarp, placas, librería de Python...), el módulo
define ``portable(carpeta)``, que devuelve el modelo en el formato común de los exportadores
(ver ``comun/portable.py`` y docs/exportadores.md).

La sección de Pruebas mantiene los modelos cargados en un proceso aparte. Si cargar el
modelo es lento (una red de Keras), el módulo puede definir ``cargar(carpeta)``, que
lee el modelo una vez y devuelve una función ``entradas -> probabilidades``.

``control.paso`` lanza :class:`Cancelado` si se ha pedido cancelar, así que el módulo
no tiene que ocuparse de ello. La pausa solo se ofrece si el manifiesto dice
``pausable = true``.
"""

from __future__ import annotations

import io
import random
import wave
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

VERSION_API = 1


class Cancelado(Exception):
    """Se ha pedido cancelar el trabajo."""


class ErrorModulo(Exception):
    """Error que se muestra al usuario tal cual (p. ej. «hacen falta más ejemplos»)."""


class _Pausado:
    """Valor que devuelve entrenar() cuando se pausa (ver Control.pausado)."""


PAUSADO = _Pausado()


@dataclass
class Datos:
    """Ejemplos del proyecto en el momento de encolar el entrenamiento."""

    tipo: str                              # texto | imagen | audio | numeros
    clases: list[str]
    ejemplos: list[tuple[Path, int]]       # (ruta del archivo, índice de la clase)
    idioma: str = "es"
    cache: Path | None = None              # carpeta para guardar rasgos ya calculados (ver comun/cache.py)
    columnas: list[str] | None = None      # proyectos de números: nombre de cada columna

    @property
    def etiquetas(self) -> list[int]:
        return [c for _, c in self.ejemplos]

    def cuenta_por_clase(self) -> list[int]:
        cuenta = Counter(self.etiquetas)
        return [cuenta.get(i, 0) for i in range(len(self.clases))]

    def dividir(self, proporcion_validacion: float = 0.2, semilla: int = 1) -> tuple[list[int], list[int]]:
        """Separa índices de entrenamiento y validación manteniendo la proporción de cada clase.
        Las clases con menos de 5 ejemplos se usan solo para entrenar."""
        azar = random.Random(semilla)
        entreno, validacion = [], []
        for c in range(len(self.clases)):
            indices = [i for i, (_, e) in enumerate(self.ejemplos) if e == c]
            azar.shuffle(indices)
            n_val = int(round(len(indices) * proporcion_validacion)) if len(indices) >= 5 else 0
            validacion += indices[:n_val]
            entreno += indices[n_val:]
        return sorted(entreno), sorted(validacion)


class Control:
    """Comunicación con la cola: progreso, cancelación y pausa. Lo crea la plataforma."""

    def __init__(self, informar, pausable: bool):
        self._informar = informar
        self.pausable = pausable

    def paso(self, progreso: float, mensaje: str = "") -> str:
        """Informa del progreso (0 a 1). Devuelve "seguir" o "pausar"; lanza Cancelado si se cancela."""
        orden = self._informar(max(0.0, min(1.0, float(progreso))), str(mensaje)[:500])
        if orden == "cancelar":
            raise Cancelado()
        return "pausar" if orden == "pausar" and self.pausable else "seguir"

    @staticmethod
    def pausado():
        return PAUSADO


class Algoritmo:
    """Clase base de los módulos."""

    def __init__(self, manifiesto: dict, carpeta: Path):
        self.manifiesto = manifiesto
        self.carpeta = carpeta

    def entrenar(self, datos: Datos, parametros: dict, control: Control, salida: Path, punto: Path):
        """Entrena y guarda el modelo en `salida`. Devuelve las métricas (ver metricas())
        o control.pausado() tras guardar el estado en la carpeta `punto`. Si `punto`
        tiene contenido, se está reanudando."""
        raise NotImplementedError

    def datos_de_prueba(self, tipo: str, carpeta: Path) -> Datos:
        """Conjunto sintético con el que se prueba el módulo al instalarlo. Lo sustituyen los módulos
        que solo aceptan ciertos datos, como los de una placa concreta."""
        return datos_de_prueba(tipo, carpeta)

    def predecir(self, carpeta: Path, entradas: list) -> list[list[float]]:
        """Probabilidades por clase para cada entrada: una ruta (Path) de archivo o, en los
        proyectos de texto, también el texto mismo (str); en los de números, también la fila
        (lista de números)."""
        raise NotImplementedError

    def cargar(self, carpeta: Path):
        """Prepara el modelo de `carpeta` para predecir muchas veces seguidas. Devuelve una
        función que recibe las entradas (como predecir) y da las probabilidades. Por defecto
        llama a predecir() cada vez; los módulos con modelos lentos de leer la sustituyen."""
        carpeta = Path(carpeta)
        return lambda entradas: self.predecir(carpeta, entradas)

    def portable(self, carpeta: Path) -> dict:
        """Modelo de `carpeta` en el formato común de los exportadores (comun/portable.py).
        Obligatorio si el manifiesto declara destinos."""
        raise NotImplementedError


# --- Utilidades para los módulos --------------------------------------------------------

def leer_texto(ruta: Path) -> str:
    return Path(ruta).read_text(encoding="utf-8")


def leer_numeros(entrada) -> list[float]:
    """Fila de un proyecto de números: una lista de números o la ruta de su archivo .csv."""
    if isinstance(entrada, (list, tuple)):
        return [float(v) for v in entrada]
    if isinstance(entrada, str) and not entrada.endswith(".csv"):
        texto = entrada
    else:
        texto = Path(entrada).read_text(encoding="utf-8")
    return [float(v) for v in texto.strip().split(",")]


def leer_imagen(ruta: Path, lado: int = 96, gris: bool = False):
    """Imagen como matriz numpy (lado × lado × 3, o × 1 en gris) con valores de 0 a 1."""
    import numpy as np
    from PIL import Image, ImageOps

    with Image.open(ruta) as img:
        img = ImageOps.fit(img.convert("L" if gris else "RGB"), (lado, lado))
        a = np.asarray(img, dtype=np.float32) / 255.0
    return a[..., None] if gris else a


def leer_audio(ruta: Path):
    """Sonido como vector numpy float32 entre -1 y 1 (16 kHz, mono)."""
    import numpy as np

    with wave.open(str(ruta), "rb") as w:
        datos = w.readframes(w.getnframes())
    return np.frombuffer(datos, dtype="<i2").astype(np.float32) / 32768.0


def metricas(reales: list[int], predichas: list[int], clases: list[str]) -> dict:
    """Exactitud global, exactitud (sensibilidad) y precisión por clase, y matriz de confusión
    (filas: clase real; columnas: clase predicha)."""
    n = len(clases)
    matriz = [[0] * n for _ in range(n)]
    for r, p in zip(reales, predichas):
        matriz[r][p] += 1
    total = len(reales)
    aciertos = sum(matriz[i][i] for i in range(n))
    por_clase = []
    for i, nombre in enumerate(clases):
        fila = sum(matriz[i])
        columna = sum(matriz[j][i] for j in range(n))
        por_clase.append({"clase": nombre, "ejemplos": fila,
                          "exactitud": matriz[i][i] / fila if fila else None,
                          "precision": matriz[i][i] / columna if columna else None})
    return {"exactitud": aciertos / total if total else None, "ejemplos_validacion": total,
            "por_clase": por_clase, "matriz": matriz}


# --- Datos sintéticos para la prueba de los módulos ----------------------------------------

def datos_de_prueba(tipo: str, carpeta: Path, por_clase: int = 12) -> Datos:
    """Crea un conjunto pequeño y fácil (dos clases) para comprobar que un módulo funciona."""
    import numpy as np
    from PIL import Image

    carpeta.mkdir(parents=True, exist_ok=True)
    azar = np.random.default_rng(7)
    ejemplos = []
    if tipo == "texto":
        frases = [["hola amigo", "buenos días", "hola qué tal", "buenas tardes", "hola a todos", "qué tal estás"],
                  ["adiós amigo", "hasta luego", "nos vemos", "hasta mañana", "adiós a todos", "chao"]]
        for c, lista in enumerate(frases):
            for i in range(por_clase):
                ruta = carpeta / f"{c}_{i}.txt"
                ruta.write_text(f"{lista[i % len(lista)]} {i}", encoding="utf-8")
                ejemplos.append((ruta, c))
        return Datos("texto", ["saludo", "despedida"], ejemplos)
    if tipo == "imagen":
        colores = [(220, 40, 40), (40, 60, 220)]
        for c, color in enumerate(colores):
            for i in range(por_clase):
                ruido = azar.integers(-30, 30, size=(64, 64, 3))
                a = np.clip(np.array(color)[None, None, :] + ruido, 0, 255).astype("uint8")
                ruta = carpeta / f"{c}_{i}.jpg"
                Image.fromarray(a).save(ruta, "JPEG")
                ejemplos.append((ruta, c))
        return Datos("imagen", ["rojo", "azul"], ejemplos)
    if tipo == "audio":
        t = np.arange(16000) / 16000
        for c, frecuencia in enumerate([300, 2500]):
            for i in range(por_clase):
                senal = 0.5 * np.sin(2 * np.pi * (frecuencia + 20 * i) * t) + 0.05 * azar.standard_normal(16000)
                pcm = (np.clip(senal, -1, 1) * 32000).astype("<i2").tobytes()
                b = io.BytesIO()
                with wave.open(b, "wb") as w:
                    w.setnchannels(1)
                    w.setsampwidth(2)
                    w.setframerate(16000)
                    w.writeframes(pcm)
                ruta = carpeta / f"{c}_{i}.wav"
                ruta.write_bytes(b.getvalue())
                ejemplos.append((ruta, c))
        return Datos("audio", ["grave", "agudo"], ejemplos)
    if tipo == "numeros":
        # Dos nubes de puntos en 3 dimensiones, separadas en la primera columna.
        for c in range(2):
            for i in range(por_clase):
                fila = [c * 4.0 + azar.normal(0, 0.6), azar.normal(10, 2), azar.normal(-1, 0.5)]
                ruta = carpeta / f"{c}_{i}.csv"
                ruta.write_text(",".join(f"{v:.6g}" for v in fila), encoding="utf-8")
                ejemplos.append((ruta, c))
        return Datos("numeros", ["quieto", "en marcha"], ejemplos, columnas=["aceleracion", "temperatura", "giro"])
    raise ValueError(tipo)

