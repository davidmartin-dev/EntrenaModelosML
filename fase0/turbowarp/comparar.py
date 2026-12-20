"""Compara la extensión de TurboWarp (TensorFlow.js) con Keras en el servidor.

Uso: python comparar.py RUTA_FLORES RUTA_TFJS_MIN RUTA_BASE RUTA_CABEZA
"""

import base64
import json
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
import tensorflow as tf

from construir_extension import construir

AQUI = Path(__file__).parent
keras = tf.keras


def main(flores, tfjs, base, cabeza):
    flores, tfjs, base, cabeza = map(Path, (flores, tfjs, base, cabeza))
    modelo = json.loads(cabeza.read_text())
    tmp = Path(tempfile.mkdtemp())
    ext = tmp / "extension.js"
    ext.write_text(construir(tfjs, base, cabeza, "Flores"))
    imgs, X = [], []
    for nombre in modelo["clases"]:
        for f in sorted((flores / nombre).glob("*.jpg"))[-7:]:  # imágenes no usadas al entrenar (en general)
            x = keras.utils.img_to_array(keras.utils.load_img(f, target_size=(224, 224))).astype(np.uint8)
            rgba = np.concatenate([x, np.full((224, 224, 1), 255, np.uint8)], axis=2)
            imgs.append({"ancho": 224, "alto": 224, "rgba": base64.b64encode(rgba.tobytes()).decode()})
            X.append(x.astype(np.float32))
    (tmp / "imgs.json").write_text(json.dumps(imgs))
    red = keras.applications.MobileNetV2(input_shape=(224, 224, 3), alpha=0.35, include_top=False,
                                         pooling="avg", weights="imagenet")
    E = red.predict(np.array(X) / 127.5 - 1, verbose=0)
    logits = E @ np.array(modelo["W"]) + np.array(modelo["b"])
    py = np.exp(logits - logits.max(1, keepdims=True))
    py /= py.sum(1, keepdims=True)
    subprocess.run(["node", str(AQUI / "probar_en_node.js"), str(ext), str(tmp / "imgs.json"), str(tmp / "s.json")],
                   check=True)
    s = json.loads((tmp / "s.json").read_text())
    js = np.array(s["probs"])
    print(f"Tamaño de la extensión: {ext.stat().st_size / 1e6:.1f} MB")
    print(f"Bloques: {s['bloques']}")
    print(f"Carga del modelo en Node (CPU, sin WebGL): {s['carga_ms']} ms; {s['ms_por_imagen']:.0f} ms por imagen")
    print(f"Imágenes: {len(js)}; misma clase en JS y Keras: {(js.argmax(1) == py.argmax(1)).mean():.0%}")
    print(f"Diferencia máxima de probabilidad JS - Keras: {np.abs(js - py).max():.2e}")


if __name__ == "__main__":
    main(*sys.argv[1:5])
