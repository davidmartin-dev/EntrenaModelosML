"""Motor de EntrenaModelosML para usar un modelo exportado (formato «portable», versión 1).

Solo necesita numpy (y Pillow para leer imágenes). Es el motor de referencia: los de
JavaScript, Java y C++ hacen las mismas cuentas, y las pruebas de la plataforma comparan
sus resultados con este y con el servidor.

    from motor import Modelo
    m = Modelo("modelo.json")
    clase, confianza, confianzas = m.predecir("foto.jpg")    # o un texto, o un .wav

Licencia MIT. https://github.com/davidmartin-dev/EntrenaModelosML
"""

from __future__ import annotations

import base64
import json
import math
import unicodedata
import wave
from pathlib import Path

import numpy as np

VERSION_FORMATO = 1

# --- Tablas ------------------------------------------------------------------------------

_TIPOS = {"f32": "<f4", "f16": "<f2", "i32": "<i4", "i16": "<i2", "i8": "i1", "u8": "u1"}


def tabla(d) -> np.ndarray:
    """Convierte {"tipo", "forma", "b64"} en una matriz numpy (float32 o entera)."""
    if d is None:
        return None
    a = np.frombuffer(base64.b64decode(d["b64"]), dtype=_TIPOS[d["tipo"]]).reshape(d["forma"])
    return a.astype(np.float32) if d["tipo"] in ("f32", "f16") else a.astype(np.int64)


# --- Texto -------------------------------------------------------------------------------

_MAPA = str.maketrans("áàäâéèëêíìïîóòöôúùüûñç", "aaaaeeeeiiiioooouuuunc")


def tokenizar(texto: str) -> list[str]:
    """Minúsculas, vocales acentuadas, ü, ñ y ç a su letra base; cualquier otro carácter que
    no sea letra o cifra ASCII separa palabras."""
    texto = texto.lower().translate(_MAPA)
    tokens, actual = [], []
    for ch in texto:
        if ch.isascii() and ch.isalnum():
            actual.append(ch)
        elif actual:
            tokens.append("".join(actual))
            actual = []
    if actual:
        tokens.append("".join(actual))
    return tokens


# --- Frases (2.0): troceado en subpalabras como BERT multilingüe y media de vectores -------

def _es_control(ch: str) -> bool:
    return ch not in "\t\n\r" and unicodedata.category(ch) in ("Cc", "Cf", "Cn", "Co")


def _es_cjk(cp: int) -> bool:
    return (0x4E00 <= cp <= 0x9FFF or 0x3400 <= cp <= 0x4DBF or 0x20000 <= cp <= 0x2A6DF or 0x2A700 <= cp <= 0x2B73F
            or 0x2B740 <= cp <= 0x2B81F or 0x2B820 <= cp <= 0x2CEAF or 0xF900 <= cp <= 0xFAFF or 0x2F800 <= cp <= 0x2FA1F)


def _es_puntuacion(ch: str) -> bool:
    return (ch.isascii() and not ch.isalnum() and 33 <= ord(ch) <= 126) or unicodedata.category(ch).startswith("P")


def palabras_bert(texto: str) -> list[str]:
    """Normaliza como BertNormalizer (limpia, separa ideogramas, quita tildes, minúsculas) y
    separa por espacios y signos de puntuación (cada signo, una palabra)."""
    limpio = []
    for ch in texto:
        cp = ord(ch)
        if cp == 0 or cp == 0xFFFD or _es_control(ch):
            continue
        if ch.isspace():
            limpio.append(" ")
        elif _es_cjk(cp):
            limpio.append(f" {ch} ")
        else:
            limpio.append(ch)
    t = unicodedata.normalize("NFD", "".join(limpio))
    t = "".join(c for c in t if unicodedata.category(c) != "Mn").lower()
    palabras, actual = [], []
    for ch in t:
        if ch.isspace() or _es_puntuacion(ch):
            if actual:
                palabras.append("".join(actual))
                actual = []
            if not ch.isspace():
                palabras.append(ch)
        else:
            actual.append(ch)
    if actual:
        palabras.append("".join(actual))
    return palabras


def subpalabras(texto: str, indice: dict, desconocida: int, max_caracteres: int = 100) -> list[int]:
    """Números de las subpalabras (WordPiece: la más larga del vocabulario; «##» si sigue)."""
    ids = []
    for palabra in palabras_bert(texto):
        if len(palabra) > max_caracteres:
            ids.append(desconocida)
            continue
        trozos, inicio = [], 0
        while inicio < len(palabra):
            fin, hallado = len(palabra), None
            while inicio < fin:
                trozo = palabra[inicio:fin] if inicio == 0 else "##" + palabra[inicio:fin]
                if trozo in indice:
                    hallado = indice[trozo]
                    break
                fin -= 1
            if hallado is None:
                trozos = [desconocida]
                break
            trozos.append(hallado)
            inicio = fin
        ids.extend(trozos)
    return ids


def vector_frase(texto: str, r: dict) -> np.ndarray:
    """Media de los vectores de las subpalabras (tabla int8 × escala de cada fila), con norma 1."""
    ids = subpalabras(texto, r["_indice"], r["desconocida"], r.get("max_caracteres", 100))
    x = np.zeros(r["dimension"], dtype=np.float64)
    for i in ids:
        x += r["_vectores"][i] * float(r["_escalas"][i])
    if ids:
        x /= len(ids)
    n = math.sqrt(float(x @ x))
    return x / n if n > 0 else x


def _leer_texto(entrada) -> str:
    if isinstance(entrada, Path):
        return entrada.read_text(encoding="utf-8")
    return str(entrada)


def _leer_numeros(entrada) -> np.ndarray:
    """Fila de números: lista, texto («1.5,2,3» o «1,5;2;3») o ruta de un .csv de una línea."""
    if isinstance(entrada, Path):
        entrada = entrada.read_text(encoding="utf-8").strip().splitlines()[0]
    if isinstance(entrada, str):
        t = entrada.strip()
        if ";" in t or "\t" in t:
            celdas = [c.replace(",", ".") for c in t.replace("\t", ";").split(";")]
        else:
            celdas = t.split(",") if "," in t else t.split()
        entrada = [float(c) for c in celdas]
    return np.asarray(entrada, dtype=np.float32)


# --- Imagen ------------------------------------------------------------------------------

def _leer_imagen(entrada, lado: int, gris: bool) -> np.ndarray:
    """Recorte cuadrado centrado a lado × lado, valores de 0 a 255 (como el servidor)."""
    from PIL import Image, ImageOps

    if isinstance(entrada, np.ndarray):
        img = Image.fromarray(np.asarray(entrada, dtype=np.uint8))
    elif isinstance(entrada, (str, Path)):
        img = Image.open(entrada)
    else:
        img = entrada  # imagen de Pillow
    img = ImageOps.fit(img.convert("L" if gris else "RGB"), (lado, lado))
    a = np.asarray(img, dtype=np.float32)
    return a[..., None] if gris else a


# --- Audio -------------------------------------------------------------------------------

FS = 16000


def _leer_audio(entrada) -> np.ndarray:
    """1 s de sonido mono a 16 kHz, float32 entre -1 y 1. Acepta un .wav o una matriz."""
    if isinstance(entrada, (str, Path)):
        with wave.open(str(entrada), "rb") as w:
            canales, ancho, frecuencia = w.getnchannels(), w.getsampwidth(), w.getframerate()
            datos = w.readframes(w.getnframes())
        if ancho == 2:
            x = np.frombuffer(datos, dtype="<i2").astype(np.float32) / 32768.0
        elif ancho == 1:
            x = (np.frombuffer(datos, dtype="u1").astype(np.float32) - 128) / 128.0
        else:
            x = np.frombuffer(datos, dtype="<i4").astype(np.float32) / 2147483648.0
        x = x.reshape(-1, canales).mean(1) if canales > 1 else x
        if frecuencia != FS:
            t = np.arange(int(len(x) * FS / frecuencia)) * frecuencia / FS
            x = np.interp(t, np.arange(len(x)), x).astype(np.float32)
    else:
        x = np.asarray(entrada, dtype=np.float32)
    x = x[:FS]
    return np.pad(x, (0, FS - len(x)))


def _banco_mel(bandas, fft, fmin, fmax) -> np.ndarray:
    def hz_a_mel(f):
        return 2595.0 * np.log10(1.0 + f / 700.0)

    def mel_a_hz(m):
        return 700.0 * (10.0 ** (m / 2595.0) - 1.0)

    puntos = mel_a_hz(np.linspace(hz_a_mel(fmin), hz_a_mel(fmax), bandas + 2))
    frec = np.arange(fft // 2 + 1) * FS / fft
    banco = np.zeros((bandas, fft // 2 + 1), dtype=np.float32)
    for b in range(bandas):
        subida = (frec - puntos[b]) / (puntos[b + 1] - puntos[b])
        bajada = (puntos[b + 2] - frec) / (puntos[b + 2] - puntos[b + 1])
        banco[b] = np.maximum(0, np.minimum(subida, bajada))
    return banco


def log_mel(x: np.ndarray, r: dict) -> np.ndarray:
    """Espectrograma log-mel (tramas × bandas) de 1 s, especificación de la fase 0."""
    ventana, salto, fft = r["ventana"], r["salto"], r["fft"]
    tramas = 1 + (len(x) - ventana) // salto
    hann = (0.5 - 0.5 * np.cos(2 * np.pi * np.arange(ventana) / ventana)).astype(np.float32)
    idx = np.arange(tramas)[:, None] * salto + np.arange(ventana)[None, :]
    t = np.zeros((tramas, fft), dtype=np.float32)
    t[:, :ventana] = x[idx] * hann
    potencia = np.abs(np.fft.rfft(t, axis=1)) ** 2
    banco = _banco_mel(r["bandas"], fft, r["fmin"], r["fmax"])
    return np.log(potencia @ banco.T + r["eps"]).astype(np.float32)


def mfcc(x: np.ndarray, r: dict) -> np.ndarray:
    """Resumen de los MFCC: media y desviación del segundo y media de `segmentos` tramos."""
    lm = log_mel(x, r)
    bandas, n = r["bandas"], r["coeficientes"]
    k = np.arange(n)[:, None]
    dct = np.cos(np.pi / bandas * (np.arange(bandas) + 0.5) * k) * np.sqrt(2.0 / bandas)
    dct[0] /= np.sqrt(2.0)
    c = lm @ dct.astype(np.float32).T
    partes = [c.mean(0), c.std(0)] + [t.mean(0) for t in np.array_split(c, r["segmentos"])]
    return np.concatenate(partes).astype(np.float32)


def parches_yamnet(x: np.ndarray, r: dict, mel: np.ndarray) -> np.ndarray:
    """Parches log-mel de YAMNet (n × 96 × 64): STFT de magnitud con ventana de Hann periódica."""
    ventana, salto, fft = r["ventana"], r["salto"], r["fft"]
    largo_parche, salto_parche = r["parche"], r["salto_parche"]
    minimo = (largo_parche - 1) * salto + ventana            # muestras para el primer parche
    salto_muestras = salto_parche * salto
    n = max(len(x), minimo)
    n = minimo + salto_muestras * math.ceil((n - minimo) / salto_muestras)
    x = np.pad(x, (0, n - len(x)))
    tramas = 1 + (n - ventana) // salto
    hann = (0.5 - 0.5 * np.cos(2 * np.pi * np.arange(ventana) / ventana)).astype(np.float32)
    idx = np.arange(tramas)[:, None] * salto + np.arange(ventana)[None, :]
    magnitud = np.abs(np.fft.rfft(x[idx] * hann, n=fft, axis=1)).astype(np.float32)
    lm = np.log(magnitud @ mel + r["eps"]).astype(np.float32)
    total = 1 + (tramas - largo_parche) // salto_parche
    return np.stack([lm[i * salto_parche:i * salto_parche + largo_parche] for i in range(total)])


# --- Red ---------------------------------------------------------------------------------

def _activar(x: np.ndarray, f: str | None) -> np.ndarray:
    if not f or f == "lineal":
        return x
    if f == "relu":
        return np.maximum(x, 0)
    if f == "relu6":
        return np.clip(x, 0, 6)
    if f == "sigmoide":
        return 1 / (1 + np.exp(-x))
    if f == "tanh":
        return np.tanh(x)
    if f == "softmax":
        e = np.exp(x - x.max(axis=-1, keepdims=True))
        return e / e.sum(axis=-1, keepdims=True)
    raise ValueError(f"activación desconocida: {f}")


def _rellenar(x, relleno, valor=0.0):
    t, b, i, d = relleno
    if not any(relleno):
        return x
    return np.pad(x, ((t, b), (i, d), (0, 0)), constant_values=valor)


def _conv(x, w, b, paso, relleno, profundidad: bool):
    x = _rellenar(x, relleno)
    kh, kw = w.shape[:2]
    sh, sw = paso
    H, W = (x.shape[0] - kh) // sh + 1, (x.shape[1] - kw) // sw + 1
    if profundidad:
        y = np.zeros((H, W, x.shape[2]), dtype=np.float32)
        for i in range(kh):
            for j in range(kw):
                y += x[i:i + sh * (H - 1) + 1:sh, j:j + sw * (W - 1) + 1:sw] * w[i, j, :, 0]
    elif kh == kw == 1:
        y = x[:sh * (H - 1) + 1:sh, :sw * (W - 1) + 1:sw] @ w[0, 0]
    else:
        v = np.lib.stride_tricks.sliding_window_view(x, (kh, kw), axis=(0, 1))
        v = v[:sh * (H - 1) + 1:sh, :sw * (W - 1) + 1:sw]                    # H, W, C, kh, kw
        y = v.transpose(0, 1, 3, 4, 2).reshape(H * W, -1) @ w.reshape(-1, w.shape[3])
        y = y.reshape(H, W, -1)
    return y + b if b is not None else y


def _maxpool(x, tam, paso, relleno):
    x = _rellenar(x, relleno, -np.inf)
    ph, pw = tam
    sh, sw = paso
    H, W = (x.shape[0] - ph) // sh + 1, (x.shape[1] - pw) // sw + 1
    y = np.full((H, W, x.shape[2]), -np.inf, dtype=np.float32)
    for i in range(ph):
        for j in range(pw):
            y = np.maximum(y, x[i:i + sh * (H - 1) + 1:sh, j:j + sw * (W - 1) + 1:sw])
    return y


class Red:
    """Grafo de capas (una muestra, formato alto × ancho × canales)."""

    def __init__(self, d: dict):
        self.entrada = d["entrada"]
        self.nodos = []
        for n in d["nodos"]:
            n = dict(n)
            for k in ("w", "b", "a", "c"):
                if isinstance(n.get(k), dict):
                    n[k] = tabla(n[k])
            self.nodos.append(n)

    def __call__(self, x: np.ndarray) -> np.ndarray:
        valores = [np.asarray(x).reshape(self.entrada)]
        for n in self.nodos:
            op, xs = n["op"], [valores[i] for i in n["x"]]
            x = xs[0]
            if op in ("conv", "dwconv"):
                y = _conv(x, n["w"], n.get("b"), n["paso"], n["relleno"], op == "dwconv")
            elif op == "densa":
                y = x @ n["w"] + (n["b"] if n.get("b") is not None else 0)
            elif op == "suma":
                y = xs[0] + xs[1]
            elif op == "media":
                y = x.reshape(-1, x.shape[-1]).mean(0)
            elif op == "maxpool":
                y = _maxpool(x, n["tam"], n["paso"], n["relleno"])
            elif op == "relleno":
                y = _rellenar(x, n["relleno"])
            elif op == "afin":
                y = x * n["a"] + n["c"]
            elif op == "embedding":
                y = n["w"][np.clip(x.astype(np.int64), 0, n["w"].shape[0] - 1)]
            elif op == "forma":
                y = x.reshape(n["forma"])
            elif op == "act":
                y = x
            else:
                raise ValueError(f"operación desconocida: {op}")
            valores.append(_activar(np.asarray(y, dtype=np.float32), n.get("act")))
        return valores[-1]


# --- Cabezas -----------------------------------------------------------------------------

def _softmax(z) -> np.ndarray:
    z = np.asarray(z, dtype=np.float64)
    e = np.exp(z - z.max())
    return e / e.sum()


def _arbol(arbol, x) -> np.ndarray:
    i = 0
    izq, der, rasgo, umbral = arbol["izq"], arbol["der"], arbol["rasgo"], arbol["umbral"]
    while izq[i] >= 0:
        i = izq[i] if x[rasgo[i]] <= umbral[i] else der[i]
    return arbol["valor"][i]


def _svm(c: dict, x) -> np.ndarray:
    """SVC de libsvm con probabilidades (sigmoide de Platt y acoplamiento por pares)."""
    x = (np.asarray(x, dtype=np.float64) - c["media"]) / c["escala"]
    sv = c["vectores"].astype(np.float64)
    k = np.exp(-c["gamma"] * ((sv - x) ** 2).sum(1))
    n = len(c["n_vectores"])
    inicio = np.concatenate([[0], np.cumsum(c["n_vectores"])])
    coef = c["coef"].astype(np.float64)
    r = np.zeros((n, n))
    p = 0
    for i in range(n):
        for j in range(i + 1, n):
            si, sj = slice(inicio[i], inicio[i + 1]), slice(inicio[j], inicio[j + 1])
            dec = (coef[j - 1, si] * k[si]).sum() + (coef[i, sj] * k[sj]).sum() + c["sesgo"][p]
            f = dec * c["prob_a"][p] + c["prob_b"][p]
            q = math.exp(-f) / (1 + math.exp(-f)) if f >= 0 else 1 / (1 + math.exp(f))
            r[i, j] = min(max(q, 1e-7), 1 - 1e-7)
            r[j, i] = 1 - r[i, j]
            p += 1
    return _acoplar(r)


def _acoplar(r: np.ndarray) -> np.ndarray:
    """multiclass_probability de libsvm (Wu, Lin y Weng, 2004, método 2)."""
    k = len(r)
    Q = np.zeros((k, k))
    for t in range(k):
        for j in range(k):
            if j != t:
                Q[t, t] += r[j, t] ** 2
                Q[t, j] = -r[j, t] * r[t, j]
    p = np.full(k, 1.0 / k)
    for _ in range(max(100, k)):
        Qp = Q @ p
        pQp = p @ Qp
        if np.abs(Qp - pQp).max() < 0.005 / k:
            break
        for t in range(k):
            diff = (-Qp[t] + pQp) / Q[t, t]
            p[t] += diff
            pQp = (pQp + diff * (diff * Q[t, t] + 2 * Qp[t])) / (1 + diff) / (1 + diff)
            Qp = (Qp + diff * Q[t]) / (1 + diff)
            p /= (1 + diff)
    return p


# --- Modelo ------------------------------------------------------------------------------

class Modelo:
    """Modelo exportado por EntrenaModelosML. `fuente`: ruta del .json o el dict ya leído."""

    def __init__(self, fuente):
        d = fuente if isinstance(fuente, dict) else json.loads(Path(fuente).read_text(encoding="utf-8"))
        if d.get("formato") != "entrenamodelosml" or d.get("version", 0) > VERSION_FORMATO:
            raise ValueError("No es un modelo de EntrenaModelosML compatible con este motor")
        self.tipo = d["tipo"]
        self.clases = list(d["clases"])
        self.rasgos = dict(d["rasgos"])
        self.red = Red(d["red"]) if d.get("red") else None
        self.cabeza = self._preparar_cabeza(d["cabeza"])
        if self.rasgos["tipo"] == "bolsa":
            self.rasgos["_indice"] = {w: i for i, w in enumerate(self.rasgos["vocabulario"])}
            self.rasgos["_idf"] = tabla(self.rasgos.get("idf"))
        if self.rasgos["tipo"] == "frases":
            self.rasgos["_indice"] = {w: i for i, w in enumerate(self.rasgos["vocabulario"])}
            self.rasgos["_vectores"] = tabla(self.rasgos["vectores"]).astype(np.float64)
            self.rasgos["_escalas"] = tabla(self.rasgos["escalas"]).astype(np.float64)
        if self.rasgos["tipo"] == "yamnet":
            self.rasgos["_mel"] = tabla(self.rasgos["mel"])
        if self.rasgos["tipo"] == "vector":
            self.rasgos["_media"] = tabla(self.rasgos["media"])
            self.rasgos["_escala"] = tabla(self.rasgos["escala"])

    @staticmethod
    def _preparar_cabeza(c: dict) -> dict:
        c = dict(c)
        if c["tipo"] == "bosque":
            c["arboles"] = [{k: tabla(v) for k, v in a.items()} for a in c["arboles"]]
        else:
            for k, v in list(c.items()):
                if isinstance(v, dict):
                    c[k] = tabla(v)
        return c

    def _rasgos(self, entrada):
        r = self.rasgos
        tipo = r["tipo"]
        if tipo == "bolsa":
            cuenta: dict[int, float] = {}
            for t in tokenizar(_leer_texto(entrada)):
                i = r["_indice"].get(t)
                if i is not None:
                    cuenta[i] = cuenta.get(i, 0) + 1
            if r["_idf"] is not None:
                cuenta = {i: v * float(r["_idf"][i]) for i, v in cuenta.items()}
            if r.get("norma_l2") and cuenta:
                n = math.sqrt(sum(v * v for v in cuenta.values()))
                cuenta = {i: v / n for i, v in cuenta.items()}
            return cuenta
        if tipo == "frases":
            return vector_frase(_leer_texto(entrada), r)
        if tipo == "secuencia":
            ids = [r["vocabulario"].get(t, r["desconocida"]) for t in tokenizar(_leer_texto(entrada))][:r["largo"]]
            return np.array(ids + [r["relleno"]] * (r["largo"] - len(ids)), dtype=np.float32)
        if tipo == "imagen":
            return _leer_imagen(entrada, r["lado"], r["gris"]) * np.float32(r["escala"]) + np.float32(r["desplazamiento"])
        if tipo == "log_mel":
            x = log_mel(_leer_audio(entrada), r)
            return (x - np.float32(r["media"])) / np.float32(r["desviacion"]) if "media" in r else x
        if tipo == "mfcc":
            return mfcc(_leer_audio(entrada), r)
        if tipo == "yamnet":
            return parches_yamnet(_leer_audio(entrada), r, r["_mel"])
        if tipo == "vector":
            x = _leer_numeros(entrada)
            if x.shape != (r["dimension"],):
                raise ValueError(f"la fila debe tener {r['dimension']} números")
            return ((x - r["_media"]) / r["_escala"]).astype(np.float32)
        raise ValueError(f"rasgos desconocidos: {tipo}")

    def probabilidades(self, entrada) -> list[float]:
        """Probabilidad de cada clase (en el orden de `clases`)."""
        x = self._rasgos(entrada)
        if self.red is not None:
            x = np.mean([self.red(p) for p in x], axis=0) if self.rasgos["tipo"] == "yamnet" else self.red(x)
        c = self.cabeza
        tipo = c["tipo"]
        if tipo == "ninguna":
            p = np.asarray(x, dtype=np.float64)
        elif tipo == "lineal":
            if isinstance(x, dict):
                z = c["b"].astype(np.float64) + sum(v * c["w"][i].astype(np.float64) for i, v in x.items())
            else:
                z = np.asarray(x, dtype=np.float32) @ c["w"] + c["b"]
            p = _softmax(z)
        elif tipo == "knn" and c.get("metrica") == "euclidea":
            d = np.sqrt(((c["memoria"].astype(np.float64) - np.asarray(x, dtype=np.float64)) ** 2).sum(1))
            p = np.zeros(len(self.clases))
            for j in np.argsort(d, kind="stable")[:min(c["k"], len(d))]:
                p[c["etiquetas"][j]] += 1.0 / (d[j] + 1e-6)
            p /= p.sum()
        elif tipo == "knn":
            e = np.asarray(x, dtype=np.float32)
            e = e / max(float(np.linalg.norm(e)), 1e-9)
            sim = c["memoria"] @ e
            vecinos = np.argsort(-sim, kind="stable")[:min(c["k"], len(sim))]
            p = np.zeros(len(self.clases))
            for j in vecinos:
                p[c["etiquetas"][j]] += max(float(sim[j]), 0) + 1e-6
            p /= p.sum()
        elif tipo == "bosque":
            parcial = np.mean([_arbol(a, x) for a in c["arboles"]], axis=0)
            p = np.zeros(len(self.clases))
            p[np.asarray(c["clases_vistas"], dtype=int)] = parcial
        elif tipo == "svm":
            p = np.zeros(len(self.clases))
            p[np.asarray(c["clases_vistas"], dtype=int)] = _svm(c, x)
        else:
            raise ValueError(f"cabeza desconocida: {tipo}")
        return [float(v) for v in p]

    def predecir(self, entrada):
        """(clase, confianza de 0 a 1, {clase: confianza}) para un texto, una imagen, un sonido o
        una fila de números."""
        p = self.probabilidades(entrada)
        mejor = max(range(len(p)), key=p.__getitem__)
        return self.clases[mejor], p[mejor], dict(zip(self.clases, p))
