"""Genera la extensión autocontenida de TurboWarp para un modelo de imágenes.

Uso:
  python construir_extension.py --tfjs tf.min.js --base CARPETA_BASE \
      --cabeza cabeza_224.json --nombre "Flores" --salida flores.js

CARPETA_BASE contiene model.json y group1-shard1of1.bin de la MobileNetV2 0.35
(224 px, sin capa final) que usa también Teachable Machine.
"""

from __future__ import annotations

import argparse
import base64
import json
import re
from pathlib import Path

AQUI = Path(__file__).parent


def construir(tfjs: Path, base: Path, cabeza: Path, nombre: str) -> str:
    manifiesto = json.loads((base / "model.json").read_text())
    pesos = b"".join((base / p).read_bytes() for g in manifiesto["weightsManifest"] for p in g["paths"])
    especificacion = [w for g in manifiesto["weightsManifest"] for w in g["weights"]]
    datos_base = {"topologia": manifiesto["modelTopology"], "especificacion": especificacion,
                  "pesos": base64.b64encode(pesos).decode()}
    modelo = json.loads(cabeza.read_text())
    ident = re.sub(r"[^a-z0-9]", "", nombre.lower()) or "modelo"
    texto = (AQUI / "plantilla_extension.js").read_text()
    texto = texto.replace("/* __TFJS__ */", tfjs.read_text())
    texto = texto.replace("/* __MODELO__ */ null", json.dumps(modelo))
    texto = texto.replace("/* __BASE__ */ null", json.dumps(datos_base))
    texto = texto.replace("__NOMBRE__", nombre.replace('"', "'")).replace("__ID__", ident)
    return texto


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--tfjs", type=Path, required=True)
    ap.add_argument("--base", type=Path, required=True)
    ap.add_argument("--cabeza", type=Path, required=True)
    ap.add_argument("--nombre", required=True)
    ap.add_argument("--salida", type=Path, required=True)
    a = ap.parse_args()
    a.salida.write_text(construir(a.tfjs, a.base, a.cabeza, a.nombre))
    print(f"{a.salida}: {a.salida.stat().st_size / 1e6:.1f} MB")
