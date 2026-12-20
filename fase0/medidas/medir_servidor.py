"""Mide la capacidad del servidor del colegio y recomienda un perfil de recursos.

No necesita datos reales: usa imágenes y audios sintéticos para medir tiempos.

Uso (en el servidor, con el entorno de Python de la fase 0 instalado):
    python medir_servidor.py [--imagenes-por-proyecto 150] [--proyectos 30]

Escribe un resumen en pantalla y en medidas_servidor.json.
"""

from __future__ import annotations

import argparse
import json
import os
import platform
import shutil
import time
from pathlib import Path


def info_sistema() -> dict:
    mem_kb = 0
    try:
        for linea in Path("/proc/meminfo").read_text().splitlines():
            if linea.startswith("MemTotal"):
                mem_kb = int(linea.split()[1])
    except OSError:
        pass
    modelo_cpu = ""
    try:
        for linea in Path("/proc/cpuinfo").read_text().splitlines():
            if linea.startswith("model name"):
                modelo_cpu = linea.split(":", 1)[1].strip()
                break
    except OSError:
        pass
    disco = shutil.disk_usage("/")
    return {
        "sistema": platform.platform(),
        "cpu": modelo_cpu,
        "nucleos": os.cpu_count(),
        "ram_gb": round(mem_kb / 1024 / 1024, 1),
        "disco_libre_gb": round(disco.free / 1e9, 1),
        "gpu_nvidia": shutil.which("nvidia-smi") is not None,
        "mysql_disponible": shutil.which("mysqld") is not None or Path("/run/mysqld/mysqld.sock").exists(),
    }


def medir_imagen(n_imagenes: int) -> dict:
    import numpy as np
    import tensorflow as tf
    keras = tf.keras
    rng = np.random.default_rng(0)
    res = {}
    for lado in (96, 224):
        base = keras.applications.MobileNetV2(input_shape=(lado, lado, 3), alpha=0.35, include_top=False,
                                              pooling="avg", weights="imagenet")
        X = rng.uniform(-1, 1, (n_imagenes, lado, lado, 3)).astype("float32")
        base.predict(X[:8], verbose=0)  # calentamiento
        t0 = time.time()
        E = base.predict(X, batch_size=32, verbose=0)
        res[f"embedding_{lado}_ms"] = round(1000 * (time.time() - t0) / n_imagenes, 2)
    y = rng.integers(0, 3, n_imagenes)
    cabeza = keras.Sequential([keras.Input((E.shape[1],)), keras.layers.Dense(3, activation="softmax")])
    cabeza.compile("adam", loss="sparse_categorical_crossentropy")
    t0 = time.time()
    cabeza.fit(E, y, epochs=50, batch_size=16, verbose=0)
    res["cabeza_50_epocas_s"] = round(time.time() - t0, 2)
    return res


def recomendar(info: dict, imagen: dict, proyectos: int, por_proyecto: int) -> dict:
    nucleos = info["nucleos"] or 1
    ram = info["ram_gb"]
    # Cada trabajador de TensorFlow necesita ~1,5 GB; se reservan 2 GB para el sistema y la web.
    trabajadores = max(1, min(nucleos // 2, int((ram - 2) // 1.5)))
    perfil = "pequeño" if ram < 8 else "medio" if ram < 32 else "grande"
    # Con varios trabajadores en paralelo cada uno va algo más lento (comparten núcleos).
    penalizacion = 1 + 0.15 * (trabajadores - 1)
    por_trabajo = (imagen["embedding_224_ms"] * por_proyecto / 1000 + imagen["cabeza_50_epocas_s"]) * penalizacion
    total = proyectos * por_trabajo / trabajadores
    return {"perfil": perfil, "trabajadores": trabajadores,
            "segundos_por_proyecto": round(por_trabajo, 1),
            f"minutos_para_{proyectos}_proyectos": round(total / 60, 1)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--imagenes-por-proyecto", type=int, default=150)
    ap.add_argument("--proyectos", type=int, default=30)
    a = ap.parse_args()
    info = info_sistema()
    print("Sistema:", json.dumps(info, ensure_ascii=False, indent=2))
    imagen = medir_imagen(a.imagenes_por_proyecto)
    print("Imagen:", json.dumps(imagen, indent=2))
    rec = recomendar(info, imagen, a.proyectos, a.imagenes_por_proyecto)
    print("Recomendación:", json.dumps(rec, ensure_ascii=False, indent=2))
    Path("medidas_servidor.json").write_text(json.dumps({"sistema": info, "imagen": imagen, "recomendacion": rec},
                                                        ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
