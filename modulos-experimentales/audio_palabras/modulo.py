"""Palabras de activación para la micro:bit V2, con las voces del grupo.

La red es la misma que ya se probó en la placa con una sola palabra (ADR 0022 y 0023): un segundo de sonido en 20
bandas, cuatro capas pequeñas y una respuesta por palabra. No parte de cero: `base.npz` ya distingue cientos de
palabras en castellano y aquí se reajusta entera con las grabaciones del grupo. Para que aprenda también a callar,
`banco.npz` trae los rasgos (no el sonido) de miles de palabras dichas por otras personas.

Los aciertos se miden como responde la placa: dos respuestas seguidas por encima de la seguridad.
"""

from __future__ import annotations

import unicodedata
from functools import lru_cache
from pathlib import Path

import numpy as np

from entrenamodelosml.modulos.api import Algoritmo, Datos, ErrorModulo
from entrenamodelosml.modulos.comun import entreno, portable
from entrenamodelosml.modulos.comun.api_audio import leer_audio_ajustado

FS, LARGO = 11111, 11111            # la micro:bit V2 da 11 111 muestras por segundo
N, H, B, T, C, SUELO = 512, 256, 20, 40, 40, 8.0
CADA, SEGUIDAS, DESCANSO = 4, 2, 11     # una respuesta cada 4 tramas; dos seguidas; un segundo de descanso
SEGURIDAD = 0.7                     # la que propone el bloque de MakeCode
MAX_PALABRAS = 3
RECOMENDADAS = 24                   # grabaciones de cada palabra
CORTA = 0.35                        # segundos de voz por debajo de los cuales se confunde mucho
FALSAS_POR_HORA = 1.0
PASOS = {"rapido": 400, "normal": 1000, "largo": 2000}
VARIANTES, VARIANTES_FONDO, MEDIAS = 2000, 1500, 600
# Principios de palabra con los que se reconoce la clase de «todo lo demás» en los idiomas de la plataforma, sin tildes.
RESTO = ("otra", "otro", "altra", "altre", "altri", "outra", "outro", "other", "autre", "andere", "beste", "fondo", "fons",
         "fundo", "background", "hintergrund", "hondo", "sfondo", "ruido", "soroll", "noise", "bruit", "rumore", "gerausch",
         "zarata")
# «Silencio» puede ser también una palabra que se quiera reconocer: solo cuenta si no hay otra clase para lo demás.
SILENCIO = ("silenc", "silenz", "stille", "isilt")


def _nota(clave: str, tipo: str = "aviso", **datos) -> dict:
    return {"clave": clave, "tipo": tipo, "datos": datos}


def clases_de_resto(nombres: list[str]) -> list[int]:
    """Clases que, por su nombre, recogen todo lo que no es una palabra de activación."""
    def empieza(nombre, principios):
        plano = "".join(c for c in unicodedata.normalize("NFD", nombre.lower()) if unicodedata.category(c) != "Mn")
        return any(t.startswith(principios) for t in "".join(c if c.isalnum() else " " for c in plano).split())
    return ([i for i, c in enumerate(nombres) if empieza(c, RESTO)]
            or [i for i, c in enumerate(nombres) if empieza(c, SILENCIO)])


# --- Rasgos: los mismos que calcula la placa ---------------------------------------------------

@lru_cache(maxsize=1)
def filtros() -> np.ndarray:
    mel = lambda f: 1127 * np.log(1 + f / 700)                                          # noqa: E731
    p = 700 * (np.exp(np.linspace(mel(100), mel(5200), B + 2) / 1127) - 1)
    f = np.arange(N // 2 + 1) * FS / N
    return np.array([np.clip(np.minimum((f - a) / (c - a), (d - f) / (d - c)), 0, 1)
                     for a, c, d in zip(p, p[1:], p[2:])], np.float32)


def bandas(x: np.ndarray) -> np.ndarray:
    """(n, muestras) → (n, tramas, B): logaritmo de la energía de cada banda, un cuadro cada 23 ms."""
    from scipy.fft import rfft

    tramas = np.lib.stride_tricks.sliding_window_view(x, N, axis=1)[:, ::H]
    ventana = (0.5 - 0.5 * np.cos(2 * np.pi * np.arange(N) / N)).astype(np.float32)
    return np.log(np.abs(rfft(tramas * ventana, axis=2)) ** 2 @ filtros().T + 1e-12).astype(np.float32)


def normalizar(L: np.ndarray) -> np.ndarray:
    """Ventanas (n, T, B): sin el volumen ni el color del micrófono."""
    L = np.maximum(L, L.max((1, 2), keepdims=True) - SUELO)
    return (L - L.mean(1, keepdims=True)) / 2


def leer(ruta) -> np.ndarray:
    from scipy.signal import resample_poly

    y = resample_poly(leer_audio_ajustado(ruta), 25, 36).astype(np.float32)
    return np.pad(y[:LARGO], (0, max(0, LARGO - len(y))))


def localizar(x: np.ndarray) -> tuple[int, int] | None:
    """Principio y final de lo que suena en el segundo, o None si no destaca nada."""
    from scipy.signal import butter, sosfiltfilt

    z = sosfiltfilt(butter(4, [150, 5000], "band", fs=FS, output="sos"), x)
    e = np.sqrt(np.convolve(z ** 2, np.ones(330) / 330, "same")[::111])
    d = 20 * np.log10(e + 1e-6)
    ruido, pico = np.percentile(d, 10), d.max()
    if pico < -60:
        return None
    suena = np.flatnonzero(d > max(ruido + 0.35 * (pico - ruido), pico - 25))
    grupos = np.split(suena, np.flatnonzero(np.diff(suena) > 22) + 1)
    g = max(grupos, key=lambda i: float((e[i] ** 2).sum()))
    return int(g[0] * 111), int(min(LARGO, (g[-1] + 1) * 111))


def centrar(x: np.ndarray, desde: int, hasta: int) -> np.ndarray:
    salto = LARGO // 2 - (desde + hasta) // 2
    y = np.zeros_like(x)
    y[max(0, salto):LARGO + min(0, salto)] = x[max(0, -salto):LARGO - max(0, salto)]
    return y


# --- Variaciones de las grabaciones ------------------------------------------------------------

def _fuerza(x):
    return np.sqrt((x ** 2).mean(1, keepdims=True) + 1e-9)


def variar(x: np.ndarray, azar, aislar: float = 0.55) -> np.ndarray:
    """Copias con otra velocidad y tono, otra sala, otro micrófono, ruido y otro volumen."""
    from scipy.fft import irfft, rfft

    n, largo = x.shape
    un = lambda a, b: azar.uniform(a, b, (n, 1)).astype(np.float32)                     # noqa: E731
    t = np.arange(largo, dtype=np.float32)[None]
    dentro = np.clip((un(2800, 4200) - np.abs(t - largo / 2)) / 300 + 1, 0, 1)
    x = np.where(azar.random((n, 1)) < aislar, x * dentro, x)
    pos = (t - largo / 2) * un(.85, 1.18) + largo / 2 + un(-1600, 1600)
    i = np.clip(np.floor(pos), 0, largo - 2).astype(int)
    fr = np.clip(pos - i, 0, 1).astype(np.float32)
    y = np.take_along_axis(x, i, 1) * (1 - fr) + np.take_along_axis(x, i + 1, 1) * fr
    y = np.where((pos >= 0) & (pos < largo - 1), y, 0)
    y = y / _fuerza(y)
    f = np.linspace(0, 1, 8193, dtype=np.float32)
    ondas = np.stack([g(np.pi * k * f) for k in range(1, 5) for g in (np.cos, np.sin)]).astype(np.float32)
    ecu = np.exp(((azar.random((n, 8)) * 7 - 3.5) @ ondas) * .115).astype(np.float32)
    seg = np.arange(4000, dtype=np.float32)[None] / FS
    sala = azar.normal(size=(n, 4000)).astype(np.float32) * np.exp(-6.9 * seg / un(.05, .45)) * un(0, .12)
    sala *= azar.random((n, 1)) < .7
    sala[:, 0] = 1
    y = irfft(rfft(y, 16384) * ecu * rfft(sala, 16384), 16384)[:, :largo]
    y = y / _fuerza(y)
    color = (np.arange(8193, dtype=np.float32)[None] + 20) ** -un(0, 1.1)
    ruido = irfft(rfft(azar.normal(size=(n, 16384)).astype(np.float32)) * color)[:, :largo]
    y = (y + ruido / _fuerza(ruido) * 10 ** (-un(3, 40) / 20)) * 10 ** (-un(8, 40) / 20)
    paso = 2.0 ** -un(9, 13)                                                            # el conversor de la placa
    return (np.round(y / paso) * paso).astype(np.float32)


def _variantes(X: np.ndarray, cuantas: int, azar, avanza, **kw) -> np.ndarray:
    """Rasgos (cuantas, tramas, B) de variaciones de X, repartidas por igual entre las grabaciones."""
    orden = np.concatenate([azar.permutation(len(X)) for _ in range(-(-cuantas // len(X)))])[:cuantas]
    salida = []
    for trozo in np.array_split(orden, max(1, cuantas // 100)):
        salida.append(bandas(variar(X[trozo], azar, **kw)))
        avanza(len(trozo))
    return np.concatenate(salida)


def mitades(X: np.ndarray, sitios: list[tuple[int, int]], cuantas: int, azar) -> np.ndarray:
    """Medias palabras («pablo-», «-loví»), que no deben contar como la palabra entera."""
    salida = np.zeros((cuantas, LARGO), np.float32)
    for j, i in enumerate(azar.integers(0, len(X), cuantas)):
        desde, hasta = sitios[i]
        corte = int(desde + (hasta - desde) * azar.uniform(.35, .65))
        if j % 3:
            salida[j, :corte] = X[i, :corte]
            salida[j] = np.roll(salida[j], int(azar.integers(0, 1800)))
        else:
            salida[j, corte:] = X[i, corte:]
    return salida


@lru_cache(maxsize=1)
def banco() -> dict[str, np.ndarray]:
    """Otras palabras: (clips, tramas, B), en logaritmos y con el máximo de cada una en 0."""
    with np.load(Path(__file__).parent / "banco.npz") as z:
        return {k: (z[k].transpose(0, 2, 1) / 6 - 10).astype(np.float32) for k in z.files}


# --- La red ------------------------------------------------------------------------------------

def crear_red(tf, salidas: int):
    k = tf.keras.layers
    entrada = tf.keras.Input((T, B))
    norma = lambda i: k.BatchNormalization(momentum=.9, epsilon=1e-5, name=f"n{i}")     # noqa: E731
    x = k.Conv1D(C, 5, strides=2, name="a")(k.ZeroPadding1D(2)(entrada))
    x = k.ReLU()(norma(0)(x))
    for i in range(3):
        y = k.DepthwiseConv1D(7, padding="same", name=f"d{i}")(x)
        y = k.ReLU()(norma(i + 1)(k.Conv1D(C, 1, name=f"p{i}")(y)))
        x = k.Add()([x, y])
    x = k.Concatenate()([k.GlobalAveragePooling1D()(x), k.GlobalMaxPooling1D()(x)])
    red = tf.keras.Model(entrada, k.Dense(salidas, name="f")(k.Dropout(.15, seed=1)(x)))
    with np.load(Path(__file__).parent / "base.npz") as z:
        for i in range(4):
            red.get_layer(f"n{i}").set_weights(list(z[f"n{i}"]))
        red.get_layer("a").set_weights([z["a"], z["a_s"]])
        for i in range(3):
            red.get_layer(f"d{i}").set_weights([z[f"d{i}"][:, :, None], z[f"d{i}_s"]])
            red.get_layer(f"p{i}").set_weights([z[f"p{i}"][None], z[f"p{i}_s"]])
    return red


def plegar(red) -> dict[str, np.ndarray]:
    """Los pesos con la normalización ya incluida, en el orden en que los lee la placa."""
    def norma(i):
        g, b, m, v = red.get_layer(f"n{i}").get_weights()
        s = g / np.sqrt(v + 1e-5)
        return s, b - m * s
    s, o = norma(0)
    w, b = red.get_layer("a").get_weights()
    p = {"peso0": w.transpose(2, 0, 1) * s[:, None, None], "sesgo0": b * s + o}
    d = [red.get_layer(f"d{i}").get_weights() for i in range(3)]
    p["pesod"] = np.stack([w[:, :, 0].T for w, _ in d])
    p["sesgod"] = np.stack([b for _, b in d])
    puntos = []
    for i in range(3):
        s, o = norma(i + 1)
        w, b = red.get_layer(f"p{i}").get_weights()
        puntos.append((w[0].T * s[:, None], b * s + o))
    p["pesop"], p["sesgop"] = (np.stack(z) for z in zip(*puntos))
    w, b = red.get_layer("f").get_weights()
    p["pesof"], p["sesgof"] = w.T, b
    return {k: v.astype(np.float32) for k, v in p.items()}


def responder(p: dict, V: np.ndarray) -> np.ndarray:
    """Ventanas normalizadas (n, T, B) → (n, palabras) antes de la sigmoide. Las mismas cuentas que la placa."""
    v = np.lib.stride_tricks.sliding_window_view(np.pad(V, ((0, 0), (2, 2), (0, 0))), 5, axis=1)[:, ::2]
    a = np.maximum(v.reshape(len(V), T // 2, -1) @ p["peso0"].transpose(0, 2, 1).reshape(C, -1).T + p["sesgo0"], 0)
    for i in range(3):
        r = np.lib.stride_tricks.sliding_window_view(np.pad(a, ((0, 0), (3, 3), (0, 0))), 7, axis=1)
        y = np.einsum("ntck,ck->ntc", r, p["pesod"][i]) + p["sesgod"][i]
        a = a + np.maximum(y @ p["pesop"][i].T + p["sesgop"][i], 0)
    return np.concatenate([a.mean(1), a.max(1)], 1) @ p["pesof"].T + p["sesgof"]


def sigmoide(z):
    return 1 / (1 + np.exp(-np.clip(z, -30, 30)))


def escuchar(p: dict, L: np.ndarray) -> np.ndarray:
    """Bandas seguidas (n, tramas, B) → respuestas (n, veces, palabras), una cada CADA tramas."""
    V = np.lib.stride_tricks.sliding_window_view(L, T, axis=1)[:, ::CADA].transpose(0, 1, 3, 2)
    n, k = V.shape[:2]
    V = V.reshape(-1, T, B)
    return np.concatenate([responder(p, normalizar(v)) for v in np.array_split(V, max(1, len(V) // 2000))]).reshape(n, k, -1)


def avisos_por_fila(z: np.ndarray, umbral: float) -> np.ndarray:
    """Veces que avisaría la placa en cada fila de respuestas (filas, veces)."""
    salida = np.zeros(len(z), int)
    for i, fila in enumerate(z >= umbral):
        seguidas, libre = 0, 0
        for j, si in enumerate(fila):
            seguidas = seguidas + 1 if si else 0
            if seguidas >= SEGUIDAS and j >= libre:
                salida[i] += 1
                libre = j + DESCANSO
    return salida


def por_parejas(z: np.ndarray) -> np.ndarray:
    """Lo más segura que está de cada palabra durante dos respuestas seguidas: (n, palabras)."""
    return np.minimum(z[:, :-1], z[:, 1:]).max(1)


def en_la_placa(X: np.ndarray, azar, ruido_db: float = 20.0) -> np.ndarray:
    """Cada segundo, con ruido de fondo antes, durante y después: bandas de tres segundos."""
    n = len(X)
    y = azar.normal(size=(n, 3 * LARGO))
    y = y + np.pad(y, ((0, 0), (1, 0)))[:, :-1]                                         # con menos agudos, como un aula
    y = y / _fuerza(y) * 10 ** (-ruido_db / 20)
    y[:, LARGO:2 * LARGO] += X / _fuerza(X)
    return bandas((y * .03).astype(np.float32))


class Modulo(Algoritmo):
    prueba = False      # la comprobación al instalar solo mira que todo funcione: bastan unos pasos

    def datos_de_prueba(self, tipo, carpeta):
        import wave

        self.prueba = True
        carpeta.mkdir(parents=True, exist_ok=True)
        azar = np.random.default_rng(7)
        t = np.arange(16000) / 16000
        ejemplos = []
        for c in range(2):
            for i in range(10):
                x = azar.normal(0, .004, 16000)
                if c == 0:                                              # tres «sílabas» con un tono que sube
                    f = 180 * (1 + .1 * azar.random()) * (1 + .5 * t)
                    x += sum(np.sin(2 * np.pi * k * np.cumsum(f) / 16000) / k for k in range(1, 12)) * .1 \
                        * (np.abs(t - .5) < .3) * (np.sin(2 * np.pi * 5 * t) > -.3)
                ruta = carpeta / f"{c}_{i}.wav"
                with wave.open(str(ruta), "wb") as w:
                    w.setnchannels(1)
                    w.setsampwidth(2)
                    w.setframerate(16000)
                    w.writeframes((np.clip(x, -1, 1) * 32767).astype("<i2").tobytes())
                ejemplos.append((ruta, c))
        return Datos("audio", ["abracadabra", "otras palabras"], ejemplos)

    # --- Controles antes de aprender ---

    def clases(self, nombres: list[str]) -> tuple[list[int], int]:
        """(clases que son palabras, clase de todo lo demás)."""
        resto = clases_de_resto(nombres)
        if not resto:
            raise ErrorModulo("Falta una clase para todo lo que no es la palabra. Crea una clase que se llame «Otras palabras» y "
                              "graba en ella otras palabras, charla y el ruido del aula.")
        if len(resto) > 1:
            raise ErrorModulo("Junta en una sola clase todo lo que no es la palabra. Ahora hay varias: "
                              f"{', '.join(nombres[i] for i in resto)}.")
        palabras = [i for i in range(len(nombres)) if i != resto[0]]
        if len(palabras) > MAX_PALABRAS:
            raise ErrorModulo(f"La placa puede escuchar {MAX_PALABRAS} palabras como mucho, y hay {len(palabras)}. Borra "
                              "clases o desactívalas.")
        return palabras, resto[0]

    def preparar(self, datos, palabras: list[int]):
        """Grabaciones centradas y avisos. Las que no tienen voz o están muy cortadas no se usan."""
        X, sitios, usables = [], [], np.ones(len(datos.ejemplos), bool)
        cortadas, segundos = {}, {}
        for ruta, c in datos.ejemplos:
            x = leer(ruta)
            s = localizar(x) if c in palabras else (0, LARGO)
            X.append(x)
            sitios.append(s)
        y = np.array(datos.etiquetas)
        for c in palabras:
            suyas = np.flatnonzero(y == c)
            largos = {i: (sitios[i][1] - sitios[i][0]) / FS for i in suyas if sitios[i]}
            tipico = float(np.median(list(largos.values()))) if largos else 0.0
            segundos[c], cortadas[c] = tipico, 0
            for i in suyas:
                s = sitios[i]
                al_borde = s is not None and (s[0] < 250 or s[1] > LARGO - 250)
                if s is None or (al_borde and largos[i] < .7 * tipico):
                    usables[i] = False
                    cortadas[c] += 1
                else:
                    X[i] = centrar(X[i], *s)
                    salto = LARGO // 2 - (s[0] + s[1]) // 2
                    sitios[i] = (max(0, s[0] + salto), min(LARGO, s[1] + salto))
            if usables[suyas].sum() < 5:
                raise ErrorModulo(f"En «{datos.clases[c]}» hacen falta al menos 5 grabaciones con la palabra entera. Con "
                                  f"{RECOMENDADAS} funciona mucho mejor.")
        cuentas = {c: int((usables & (y == c)).sum()) for c in palabras}
        nombre = datos.clases
        notas = []
        pocas = [f"{nombre[c]} ({n})" for c, n in cuentas.items() if n < RECOMENDADAS]
        if pocas:
            notas.append(_nota("pocas", clases=", ".join(pocas), n=RECOMENDADAS))
        cortas = [nombre[c] for c in palabras if segundos[c] < CORTA]
        if cortas:
            notas.append(_nota("corta", clases=", ".join(cortas)))
        malas = [f"{nombre[c]} ({n})" for c, n in cortadas.items() if n]
        if malas:
            notas.append(_nota("cortadas", clases=", ".join(malas)))
        return np.stack(X), y, sitios, usables, notas

    # --- Aprender ---

    def entrenar(self, datos, parametros, control, salida, punto):
        palabras, resto = self.clases(datos.clases)
        control.paso(0.0, "Buscando la palabra en cada grabación")
        X, y, sitios, usables, notas = self.preparar(datos, palabras)
        entreno_idx, valid_idx = entreno.dividir(datos, parametros)
        entreno_idx, valid_idx = (i[usables[i]] for i in (entreno_idx, valid_idx))
        azar = np.random.default_rng(1)
        total = (VARIANTES + MEDIAS) * len(palabras) + VARIANTES_FONDO
        hechas = 0

        def avanza(n):
            nonlocal hechas
            hechas += n
            control.paso(.02 + .18 * hechas / total, f"Preparando variaciones de las grabaciones: {hechas} de {total}")

        grupos = []                                                     # (rasgos, palabra o -1, cuántos en cada tanda)
        for k, c in enumerate(palabras):
            i = entreno_idx[y[entreno_idx] == c]
            grupos.append((_variantes(X[i], VARIANTES, azar, avanza), k, 44 if len(palabras) == 1 else 32))
            medias = mitades(X[i], [sitios[j] for j in i], MEDIAS, azar)
            grupos.append((_variantes(medias, MEDIAS, azar, avanza, aislar=0), -1, 14 if len(palabras) == 1 else 8))
        i = entreno_idx[y[entreno_idx] == resto]
        if len(i):
            grupos.append((_variantes(X[i], VARIANTES_FONDO, azar, avanza, aislar=0), -1, 20))
        pesos = self.aprender(grupos, len(palabras), 40 if self.prueba else PASOS[parametros["duracion"]],
                              control, azar)
        control.paso(.92, "Midiendo como lo haría la placa")
        horas, falsas = self.calibrar(pesos, azar)
        np.savez(salida / "pesos.npz", **pesos)
        entreno.guardar_json(salida, {"algoritmo": "palabras_microbit", "clases": datos.clases, "palabras": palabras,
                                      "resto": resto})
        evaluar = valid_idx if len(valid_idx) else entreno_idx
        z = por_parejas(sigmoide(escuchar(pesos, en_la_placa(X[evaluar], azar))))
        predichas = np.where(z.max(1) >= SEGURIDAD, np.array(palabras)[z.argmax(1)], resto)
        r = entreno.resultado(y[evaluar], predichas, datos.clases, not len(valid_idx))
        notas.append(_nota("voces", "info"))
        r["avisos_modulo"] = [_nota("falsas", "info", minutos=round(horas * 60), n=int(falsas)), *notas]
        return r

    def aprender(self, grupos, salidas: int, pasos: int, control, azar) -> dict:
        tf = entreno.tf()
        tf.keras.utils.set_random_seed(1)
        red = crear_red(tf, salidas)
        otras = banco()["entreno"]
        opt = tf.keras.optimizers.AdamW(1e-3, weight_decay=1e-2)
        propios = sum(n for _, _, n in grupos)
        lote = max(200, propios + 100)
        objetivo = np.zeros((lote, salidas), np.float32)
        lugar = 0
        for _, k, n in grupos:
            if k >= 0:
                objetivo[lugar:lugar + n, k] = .98
            lugar += n
        peso = np.where(objetivo > .5, 1.3, 2.0).astype(np.float32)

        @tf.function
        def paso(x):
            with tf.GradientTape() as cinta:
                fallo = tf.reduce_mean(peso * tf.nn.sigmoid_cross_entropy_with_logits(objetivo, red(x, training=True)))
            opt.apply_gradients(zip(cinta.gradient(fallo, red.trainable_variables), red.trainable_variables))
            return fallo

        # Medias móviles de los pesos: el modelo final es más estable que el del último paso.
        media = [v.numpy() for v in red.weights]
        dificiles = np.zeros(0, int)
        for s in range(pasos):
            u = s / pasos
            opt.learning_rate.assign(1.5e-3 * min(1, (s + 1) / 50) * (.5 + .5 * np.cos(np.pi * u)) + 1e-5)
            faltan = lote - propios
            nd = faltan * 2 // 5 if len(dificiles) else 0
            i = np.concatenate([azar.integers(0, len(otras), faltan - nd), azar.choice(dificiles, nd) if nd else dificiles[:0]])
            L = np.concatenate([g[azar.integers(0, len(g), n)] for g, _, n in grupos] + [otras[i]])
            desde = int(azar.integers(0, L.shape[1] - T + 1))
            L = L[:, desde:desde + T]
            fallo = paso(normalizar(self.ensuciar(L, otras, azar)).astype(np.float32))
            d = min(.995, (s + 1) / (s + 21))
            media = [m * d + v.numpy() * (1 - d) for m, v in zip(media, red.weights)]
            if s % 200 == 199 and s + 1 < pasos:
                # Las palabras del banco que más confunde salen más veces desde ahora.
                q = azar.permutation(len(otras))[:8000]
                pesos = plegar(red)
                peor = np.concatenate([responder(pesos, normalizar(v[:, 1:1 + T])).max(1) for v in np.array_split(otras[q], 4)])
                dificiles = np.concatenate([dificiles, q[np.argsort(-peor)[:300]]])[-2000:]
            if s % 10 == 9:
                control.paso(.2 + .7 * (s + 1) / pasos, f"Aprendiendo: paso {s + 1} de {pasos}, error {float(fallo):.3f}")
        for v, m in zip(red.weights, media):
            v.assign(m)
        return plegar(red)

    def ensuciar(self, L, otras, azar):
        """Ruido y voces de fondo, sumados en las bandas."""
        n = len(L)
        tope = L.max((1, 2), keepdims=True)
        un = lambda a, b: azar.uniform(a, b, (n, 1, 1))                                 # noqa: E731
        cuesta = np.exp(-np.arange(B)[None, None] / B * un(0, 3))
        ruido = np.exp(tope - un(3, 10)) * cuesta * azar.gamma(3, 1 / 3, L.shape)
        voz = np.exp(otras[azar.integers(0, len(otras), n), :T] + tope - un(1.4, 9)) * (azar.random((n, 1, 1)) < .5)
        return np.log(np.exp(L) + ruido * (azar.random((n, 1, 1)) < .5) + voz)

    def calibrar(self, pesos: dict, azar) -> tuple[float, int]:
        """Escucha seguidas las palabras del banco que no se usan para aprender. Si salta más de una vez por hora
        con la seguridad propuesta, la hace más exigente. Devuelve (horas, falsas alarmas)."""
        prueba = banco()["prueba"]
        largo = np.concatenate([prueba[azar.permutation(len(prueba))] + azar.uniform(-1.4, .7, (len(prueba), 1, 1))
                                for _ in range(2)]).reshape(1, -1, B)
        largo = np.log(np.exp(largo) + np.exp(-6.0) * azar.gamma(3, 1 / 3, largo.shape)).astype(np.float32)
        horas = largo.shape[1] * H / FS / 3600
        z = escuchar(pesos, largo)[0]
        corte = np.log(SEGURIDAD / (1 - SEGURIDAD))
        permitidas = int(FALSAS_POR_HORA * horas)
        total = 0
        for k in range(z.shape[1]):
            for mas in np.arange(0, 3.01, .25):
                falsas = int(avisos_por_fila(z[None, :, k], corte + mas)[0])
                if falsas <= permitidas:
                    break
            pesos["sesgof"][k] -= mas
            total += falsas
        return horas, total

    # --- Usar el modelo ---

    def predecir(self, carpeta, entradas):
        return self.cargar(carpeta)(entradas)

    def cargar(self, carpeta):
        info = entreno.leer_json(carpeta)
        with np.load(Path(carpeta) / "pesos.npz") as z:
            pesos = {k: z[k] for k in z.files}

        def predecir(entradas):
            X = np.stack([leer(e) for e in entradas])
            p = por_parejas(sigmoide(escuchar(pesos, en_la_placa(X, np.random.default_rng(0), 40))))
            salida = np.zeros((len(X), len(info["clases"])))
            salida[:, info["palabras"]] = p
            salida[:, info["resto"]] = np.prod(1 - p, axis=1)
            return (salida / salida.sum(1, keepdims=True)).tolist()
        return predecir

    def portable(self, carpeta):
        info = entreno.leer_json(carpeta)
        with np.load(Path(carpeta) / "pesos.npz") as z:
            tablas = {k: portable.tabla(z[k]) for k in z.files}
        rasgos = {"tipo": "palabra_microbit", "frecuencia": FS, "ventana": N, "salto": H, "bandas": B, "tramas": T, "suelo": SUELO}
        cabeza = {"tipo": "palabras", "palabras": info["palabras"], "resto": info["resto"], "canales": C,
                  "seguidas": SEGUIDAS, "seguridad": round(SEGURIDAD * 100), **tablas}
        # «motor»: False porque las cuentas no están en los motores comunes, solo en el exportador microbit_palabras.
        return {**portable.modelo("audio", info["algoritmo"], info["clases"], rasgos, cabeza), "motor": False}
