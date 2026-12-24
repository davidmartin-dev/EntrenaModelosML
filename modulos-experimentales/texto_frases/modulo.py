"""«Entiende frases» (experimental): un modelo de frases multilingüe y una regresión logística.

Cada frase se convierte en un vector que resume su significado: se trocea en subpalabras como
BERT multilingüe y se hace la media de sus vectores, aprendidos de antemano con millones de
pares de frases parecidas en 50 idiomas (sentence-transformers/static-similarity-mrl-multilingual-v1,
Apache 2.0, 433 MB). Por eso reconoce frases con palabras que no estaban en los ejemplos
(«hasta luego» se parece a «adiós»). Encima, una regresión logística aprende las clases.

El modelo de frases se descarga la primera vez en <datos>/pesos/frases_multilingue/ (se
comprueba su huella SHA-256). Para que las descargas sean pequeñas se guarda reducido:
solo las subpalabras de alfabeto latino (57 000 de 106 000), los primeros 32 a 256 números de
cada vector (es un modelo «matrioska») y en enteros de 8 bits con una escala por fila. El
servidor usa esa misma tabla reducida, así que da lo mismo que las descargas.

Sin PyTorch ni sentence-transformers: el troceado y la media están en el motor de la plataforma.
"""

from __future__ import annotations

import hashlib
import json
import re
import shutil
import struct
import tempfile
import urllib.request
from pathlib import Path

import numpy as np

from entrenamodelosml import pesos
from entrenamodelosml.exportadores.motor import motor
from entrenamodelosml.modulos.api import Algoritmo, ErrorModulo, leer_texto
from entrenamodelosml.modulos.comun import entreno, portable, texto

REPO = "https://huggingface.co/sentence-transformers/static-similarity-mrl-multilingual-v1/resolve/main/0_StaticEmbedding/"
ARCHIVOS = {
    "tokenizer.json": "11aaf894a4ccf3d95e8830e27c0f8152791fbbff2b988e29a265580b86edd216",
    "model.safetensors": "8245ab78ee71dded845a82d2270fcb9e785b29dad0e1619f69d5390c47d9ba00",
}
MAX_DIMENSIONES = 256
LATINO = re.compile(r"^[\x21-\x7e\u00a1-\u024f]+$")


def _carpeta() -> Path:
    return pesos.carpeta_pesos() / "frases_multilingue"


def _huella(ruta: Path) -> str:
    h = hashlib.sha256()
    with open(ruta, "rb") as f:
        for bloque in iter(lambda: f.read(1 << 20), b""):
            h.update(bloque)
    return h.hexdigest()


def _descargar(nombre: str, control=None) -> Path:
    destino = _carpeta() / nombre
    if destino.exists():
        return destino
    destino.parent.mkdir(parents=True, exist_ok=True)
    if control:
        control.paso(0.02, f"Descargando el modelo de frases ({nombre}, solo la primera vez)")
    with tempfile.NamedTemporaryFile(dir=destino.parent, delete=False, suffix=".parcial") as tmp:
        ruta_tmp = Path(tmp.name)
        try:
            with urllib.request.urlopen(REPO + nombre, timeout=120) as r:
                shutil.copyfileobj(r, tmp, 1 << 20)
        except OSError as e:
            ruta_tmp.unlink(missing_ok=True)
            raise ErrorModulo(f"No se puede descargar el modelo de frases ({nombre}): {e}. "
                              f"Si el servidor no tiene Internet, copia el archivo en {destino}.") from None
    huella = ARCHIVOS[nombre]
    if huella and _huella(ruta_tmp) != huella:
        ruta_tmp.unlink(missing_ok=True)
        raise ErrorModulo(f"El modelo de frases descargado ({nombre}) no es el esperado.")
    ruta_tmp.replace(destino)
    return destino


def _reducido(control=None) -> Path:
    """Tabla reducida (subpalabras latinas, 256 números, float32), creada una vez."""
    destino = _carpeta() / "reducido_256.npz"
    if destino.exists():
        return destino
    vocabulario = json.loads(_descargar("tokenizer.json", control).read_text(encoding="utf-8"))["model"]["vocab"]
    ruta = _descargar("model.safetensors", control)
    if control:
        control.paso(0.1, "Preparando el modelo de frases (solo la primera vez)")
    with open(ruta, "rb") as f:
        n = struct.unpack("<Q", f.read(8))[0]
        cabecera = json.loads(f.read(n))["embedding.weight"]
        filas, columnas = cabecera["shape"]
        datos = np.memmap(ruta, dtype="<f4", mode="r", offset=8 + n + cabecera["data_offsets"][0], shape=(filas, columnas))
        palabras = sorted((i, p) for p, i in vocabulario.items()
                          if p == "[UNK]" or LATINO.match(p[2:] if p.startswith("##") else p))
        ids = np.array([i for i, _ in palabras])
        tabla = np.asarray(datos[ids, :MAX_DIMENSIONES], dtype=np.float32)
    tmp = destino.with_suffix(".parcial.npz")
    np.savez(tmp, vocabulario=np.array([p for _, p in palabras]), tabla=tabla)
    tmp.replace(destino)
    return destino


_cache: dict[int, dict] = {}


def rasgos(dimensiones: int, control=None) -> dict:
    """Rasgos «frases» del formato portable: vocabulario, tabla int8 y escala de cada fila."""
    if dimensiones not in _cache:
        z = np.load(_reducido(control))
        vocabulario = [str(p) for p in z["vocabulario"]]
        t = z["tabla"][:, :dimensiones].astype(np.float64)
        escalas = np.abs(t).max(axis=1) / 127
        escalas[escalas == 0] = 1
        vectores = np.clip(np.round(t / escalas[:, None]), -127, 127).astype(np.int8)
        r = {"tipo": "frases", "vocabulario": vocabulario, "desconocida": vocabulario.index("[UNK]"),
             "max_caracteres": 100, "dimension": dimensiones,
             "vectores": portable.tabla(vectores, "i8"), "escalas": portable.tabla(escalas.astype(np.float32))}
        # Para el servidor, lo mismo que hará el motor al leer el modelo descargado.
        r["_indice"] = {p: i for i, p in enumerate(vocabulario)}
        r["_vectores"] = vectores.astype(np.float64)
        r["_escalas"] = escalas.astype(np.float32).astype(np.float64)
        _cache[dimensiones] = r
    return _cache[dimensiones]


def vectores(frases: list[str], dimensiones: int, control=None) -> np.ndarray:
    r = rasgos(dimensiones, control)
    return np.array([motor.vector_frase(f, r) for f in frases])


def _probabilidades(modelo: dict, X: np.ndarray) -> list[list[float]]:
    z = X.astype(np.float32) @ np.asarray(modelo["pesos"], np.float32) + np.asarray(modelo["sesgos"], np.float32)
    return [motor._softmax(f).tolist() for f in z]


class Modulo(Algoritmo):
    def entrenar(self, datos, parametros, control, salida, punto):
        d = int(parametros["dimensiones"])
        frases = [leer_texto(r) for r, _ in datos.ejemplos]
        y = np.array(datos.etiquetas)
        entreno_idx, valid_idx = entreno.dividir(datos, parametros)
        if len(set(y[entreno_idx])) < 2:
            raise ErrorModulo("Hacen falta ejemplos de al menos dos clases para entrenar.")
        X = vectores(frases, d, control)
        control.paso(0.6, "Aprendiendo las clases con el significado de las frases")
        m = entreno.regresion_logistica(parametros["regularizacion"], max_iter=3000).fit(X[entreno_idx], y[entreno_idx])
        n = len(datos.clases)
        w = np.zeros((d, n))
        b = np.full(n, -1e3)
        if len(m.classes_) == 2:
            fila, sesgo = m.coef_[0], m.intercept_[0]
            w[:, m.classes_[0]], w[:, m.classes_[1]] = -fila / 2, fila / 2
            b[m.classes_[0]], b[m.classes_[1]] = -sesgo / 2, sesgo / 2
        else:
            w[:, m.classes_], b[m.classes_] = m.coef_.T, m.intercept_
        modelo = {"algoritmo": "frases_regresion", "clases": datos.clases, "dimensiones": d,
                  "pesos": w.astype(np.float32).tolist(), "sesgos": b.astype(np.float32).tolist()}
        control.paso(0.85, "Midiendo aciertos")
        evaluar = valid_idx if len(valid_idx) else entreno_idx
        predichas = [int(np.argmax(p)) for p in _probabilidades(modelo, X[evaluar])]
        entreno.guardar_json(salida, modelo)
        return entreno.resultado(y[evaluar], predichas, datos.clases, not len(valid_idx), dimensiones=d)

    def cargar(self, carpeta):
        modelo = entreno.leer_json(carpeta)
        rasgos(modelo["dimensiones"])
        return lambda entradas: _probabilidades(
            modelo, vectores([texto.texto_de(e) for e in entradas], modelo["dimensiones"]))

    def predecir(self, carpeta, entradas):
        return self.cargar(carpeta)(entradas)

    def portable(self, carpeta):
        m = entreno.leer_json(carpeta)
        r = {k: v for k, v in rasgos(m["dimensiones"]).items() if not k.startswith("_")}
        return portable.modelo("texto", m["algoritmo"], m["clases"], r,
                               portable.cabeza_lineal(np.asarray(m["pesos"], np.float32), m["sesgos"]))

