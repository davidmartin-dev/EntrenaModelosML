"""Pesos preentrenados que usan algunos módulos (redes base para la transferencia de aprendizaje).

Se guardan en `<datos>/pesos/`. `entrenamodelosml descargar-pesos` los descarga todos (el
instalador lo hace); si falta alguno, el módulo lo descarga la primera vez que lo necesita.
Se comprueba la huella SHA-256 de cada archivo.
"""

from __future__ import annotations

import hashlib
import os
import shutil
import tempfile
import urllib.request
from pathlib import Path

KERAS = "https://storage.googleapis.com/tensorflow/keras-applications/mobilenet_v2/"
PESOS = {
    "mobilenet_v2_0.35_224": {
        "archivo": "mobilenet_v2_0.35_224_no_top.h5",
        "url": KERAS + "mobilenet_v2_weights_tf_dim_ordering_tf_kernels_0.35_224_no_top.h5",
        "sha256": "df1c3db1d0d9193719c4c70f707c56f7021f999f825bdc57454c275cf6def19f",
        "licencia": "Apache 2.0 (Keras Applications)",
    },
    "mobilenet_v2_0.35_96": {
        "archivo": "mobilenet_v2_0.35_96_no_top.h5",
        "url": KERAS + "mobilenet_v2_weights_tf_dim_ordering_tf_kernels_0.35_96_no_top.h5",
        "sha256": "0fafa66a891086408fdeb082ae06e6600daf3266cc642e4f5154d5ba3babe3d1",
        "licencia": "Apache 2.0 (Keras Applications)",
    },
    "yamnet": {
        "archivo": "yamnet.h5",
        "url": "https://storage.googleapis.com/audioset/yamnet.h5",
        "sha256": "13c3308955bbfaef262f175ac9c40e47b134573a93984f009220dd7cc12a1744",
        "licencia": "Apache 2.0 (TensorFlow Models)",
    },
}


class ErrorPesos(Exception):
    pass


def carpeta_pesos(datos: Path | None = None) -> Path:
    if datos is None:
        datos = Path(os.environ.get("ENTRENAMODELOSML_DATOS", "datos"))
    return Path(datos) / "pesos"


def _huella(ruta: Path) -> str:
    h = hashlib.sha256()
    with open(ruta, "rb") as f:
        for bloque in iter(lambda: f.read(1 << 20), b""):
            h.update(bloque)
    return h.hexdigest()


def descargar(nombre: str, datos: Path | None = None) -> Path:
    info = PESOS[nombre]
    destino = carpeta_pesos(datos) / info["archivo"]
    destino.parent.mkdir(parents=True, exist_ok=True)
    # Copia local de Keras (~/.keras/models), si existe: evita descargarla otra vez.
    local = Path.home() / ".keras" / "models" / info["url"].rsplit("/", 1)[1]
    with tempfile.NamedTemporaryFile(dir=destino.parent, delete=False, suffix=".parcial") as tmp:
        ruta_tmp = Path(tmp.name)
        try:
            if local.exists():
                with open(local, "rb") as f:
                    shutil.copyfileobj(f, tmp)
            else:
                with urllib.request.urlopen(info["url"], timeout=60) as r:
                    shutil.copyfileobj(r, tmp)
        except OSError as e:
            ruta_tmp.unlink(missing_ok=True)
            raise ErrorPesos(f"no se pueden descargar los pesos «{nombre}»: {e}") from None
    if _huella(ruta_tmp) != info["sha256"]:
        ruta_tmp.unlink(missing_ok=True)
        raise ErrorPesos(f"los pesos «{nombre}» descargados no son los esperados")
    ruta_tmp.replace(destino)
    return destino


def ruta(nombre: str, datos: Path | None = None) -> Path:
    """Ruta del archivo de pesos; lo descarga si falta."""
    destino = carpeta_pesos(datos) / PESOS[nombre]["archivo"]
    return destino if destino.exists() else descargar(nombre, datos)


def estado(datos: Path | None = None) -> dict[str, bool]:
    return {n: (carpeta_pesos(datos) / i["archivo"]).exists() for n, i in PESOS.items()}
