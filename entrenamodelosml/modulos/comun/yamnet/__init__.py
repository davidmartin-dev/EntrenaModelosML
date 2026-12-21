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
