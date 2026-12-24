"""YAMNet (Google, licencia Apache 2.0) para la transferencia de aprendizaje en audio.

Los archivos yamnet.py, params.py y features.py son copia de
https://github.com/tensorflow/models/tree/master/research/audioset/yamnet
con un único cambio: las importaciones relativas. Los pesos (yamnet.h5) se descargan
con `entrenamodelosml descargar-pesos`.
"""

from __future__ import annotations

_MODELO = None


def modelo(ruta_pesos):
    global _MODELO
    if _MODELO is None:
        from . import params as yamnet_params
        from . import yamnet as yamnet_modelo
        m = yamnet_modelo.yamnet_frames_model(yamnet_params.Params())
        m.load_weights(str(ruta_pesos))
        _MODELO = m
    return _MODELO


def embedding(ruta_pesos, audio):
    """Vector de 1024 valores: media de los embeddings de los fragmentos de 0,96 s."""
    import numpy as np

    _, emb, _ = modelo(ruta_pesos)(np.asarray(audio, dtype=np.float32))
    return np.asarray(emb).mean(axis=0)


def portable_yamnet(ruta_pesos, capas: int = 14, parche: int | None = None, cabeza=None):
    """Rasgos (parches log-mel) y red hasta los embeddings de YAMNet en formato portable.

    `capas`: cuántas de las 14 capas se usan (con menos cabe en las placas). `parche`: tramas de cada
    parche (96 = 0,96 s). `cabeza`: (W, b) de una capa final con softmax que se añade a la red.

    La red se reconstruye con las definiciones de yamnet.py y los pesos del modelo cargado:
    convolución, 13 convoluciones separables (con normalización por lotes y ReLU) y media.
    """
    import numpy as np

    from .. import portable
    from . import params as yamnet_params
    from .yamnet import _YAMNET_LAYER_DEFS

    tf = __import__("tensorflow")
    p = yamnet_params.Params()
    m = modelo(ruta_pesos)

    def pesos(nombre):
        capa = m.get_layer(nombre)
        return {v.name.split("/")[-1].split(":")[0]: w for v, w in zip(capa.weights, capa.get_weights())}

    parche = parche or p.patch_frames
    g = portable._Grafo((parche, p.patch_bands, 1))
    x = 0

    def bn(x, nombre):
        w = pesos(nombre)
        a = w.get("gamma", np.ones_like(w["moving_mean"])) / np.sqrt(w["moving_variance"] + p.batchnorm_epsilon)
        c = w.get("beta", np.zeros_like(w["moving_mean"])) - w["moving_mean"] * a
        return g.nuevo({"op": "afin", "x": [x], "a": a, "c": c, "act": None}, g.forma(x))

    def conv(x, nombre, op, stride):
        (k,) = [w for n, w in pesos(nombre).items() if n in ("kernel", "depthwise_kernel")]
        forma = g.forma(x)
        t, b = portable._relleno_same(forma[0], k.shape[0], stride)
        i, d = portable._relleno_same(forma[1], k.shape[1], stride)
        H = (forma[0] + t + b - k.shape[0]) // stride + 1
        W = (forma[1] + i + d - k.shape[1]) // stride + 1
        canales = forma[2] if op == "dwconv" else k.shape[3]
        return g.nuevo({"op": op, "x": [x], "w": k, "b": None, "paso": [stride, stride], "relleno": [t, b, i, d],
                        "act": None}, (H, W, canales))

    def relu(x):
        return g.nuevo({"op": "act", "x": [x], "act": "relu"}, g.forma(x))

    for n, (funcion, _, stride, _) in enumerate(_YAMNET_LAYER_DEFS[:capas], start=1):
        nombre = f"layer{n}"
        if funcion.__name__ == "_conv":
            x = relu(bn(conv(x, f"{nombre}/conv", "conv", stride), f"{nombre}/conv/bn"))
        else:
            x = relu(bn(conv(x, f"{nombre}/depthwise_conv", "dwconv", stride), f"{nombre}/depthwise_conv/bn"))
            x = relu(bn(conv(x, f"{nombre}/pointwise_conv", "conv", 1), f"{nombre}/pointwise_conv/bn"))
    g.nuevo({"op": "media", "x": [x], "act": None}, (g.forma(x)[-1],))
    if cabeza is not None:
        W, b = (np.asarray(v, np.float32) for v in cabeza)
        g.nuevo({"op": "densa", "x": [len(g.nodos)], "w": W, "b": b, "act": "softmax"}, (W.shape[1],))
    portable._simplificar(g)
    red = portable._tablas(g, "f16")
    ventana = int(round(p.sample_rate * p.stft_window_seconds))
    fft = 2 ** int(np.ceil(np.log2(ventana)))
    mel = tf.signal.linear_to_mel_weight_matrix(
        num_mel_bins=p.mel_bands, num_spectrogram_bins=fft // 2 + 1, sample_rate=p.sample_rate,
        lower_edge_hertz=p.mel_min_hz, upper_edge_hertz=p.mel_max_hz).numpy()
    rasgos = {"tipo": "yamnet", "ventana": ventana, "salto": int(round(p.sample_rate * p.stft_hop_seconds)),
              "fft": fft, "eps": p.log_offset, "parche": parche,
              "salto_parche": int(round(p.patch_hop_seconds / p.stft_hop_seconds)),
              "mel": portable.tabla(mel)}
    return rasgos, red
