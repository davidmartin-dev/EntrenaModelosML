"""Entrena todos los algoritmos con los conjuntos de ejemplo y documenta su exactitud.

Usa la plataforma completa en un proceso (base de datos SQLite temporal, importación del
.zip, cola de trabajos y módulos), con un 30 % de los ejemplos de cada clase reservado para
validar. Escribe RESULTADOS.md.

Uso: python ejemplos/evaluar.py CARPETA_DE_LOS_ZIP [--salida ejemplos/RESULTADOS.md]
(los .zip los genera ejemplos/preparar.py)
"""

from __future__ import annotations

import argparse
import os
import platform
import tempfile
import time
from pathlib import Path

CONJUNTOS = [("texto", "texto_asistente.zip", "Asistente de clase"), ("imagen", "imagen_flores.zip", "Flores"),
             ("audio", "audio_ordenes.zip", "Órdenes de voz"), ("numeros", "numeros_movimiento.zip", "Movimiento (simulado)")]
CABECERA = {"X-EntrenaModelosML": "1"}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("zips", type=Path)
    ap.add_argument("--salida", type=Path, default=Path(__file__).parent / "RESULTADOS.md")
    a = ap.parse_args()
    from fastapi.testclient import TestClient

    from entrenamodelosml import cola
    from entrenamodelosml.config import Config
    from entrenamodelosml.principal import crear_app

    filas = []
    with tempfile.TemporaryDirectory() as tmp:
        cfg = Config(datos=Path(tmp), cookie_segura=False, trabajadores=1, cuota_proyecto_mb=2000)
        os.environ.setdefault("EMML_HILOS", str(os.cpu_count() or 2))
        c = TestClient(crear_app(cfg), headers=CABECERA)
        c.post("/api/instalacion/admin", json={"usuario": "admin", "nombre": "Admin", "clave": "clave-admin"})
        g = c.post("/api/grupos", json={"nombre": "Ejemplos"}).json()
        modulos = {m["id"]: m for m in c.get("/api/admin/modulos").json()["modulos"]}
        for tipo, archivo, titulo in CONJUNTOS:
            if not (a.zips / archivo).exists():
                print(f"Falta {archivo}: se salta", flush=True)
                continue
            p = c.post(f"/api/grupos/{g['id']}/proyectos", json={"nombre": titulo, "clave": "clave1234", "tipo": tipo}).json()
            base = f"/api/proyectos/{p['id']}"
            r = c.post(f"{base}/importar", files={"archivo": (archivo, (a.zips / archivo).read_bytes(), "application/zip")})
            r.raise_for_status()
            clases = c.get(f"{base}/clases").json()["clases"]
            resumen = ", ".join(f"{x['nombre']} ({x['num_ejemplos']})" for x in clases)
            algoritmos = c.get(f"{base}/algoritmos").json()["algoritmos"]
            for alg in algoritmos:
                # Dos pasadas con k vecinos y MobileNet: la segunda muestra el efecto de la caché.
                for pasada in (1, 2) if alg["id"] in ("imagen_mobilenet", "audio_yamnet") else (1,):
                    t0 = time.time()
                    t = c.post(f"{base}/entrenar", json={"modulo_id": alg["id"], "parametros": {"validacion": "30"}}).json()
                    cola.procesar_pendientes(cfg)
                    t = c.get(f"/api/trabajos/{t['id']}").json()
                    if t["estado"] != "terminado":
                        filas.append((titulo, resumen, alg["nombre"], alg["id"], None, None, None, time.time() - t0, t["mensaje"]))
                        continue
                    m = c.get(f"{base}/modelos/{t['modelo_id']}").json()
                    filas.append((titulo, resumen, alg["nombre"], alg["id"], m["metricas"]["exactitud"],
                                  m["metricas"].get("exactitud_int8"), m["bytes"], time.time() - t0,
                                  "con caché" if pasada == 2 else ""))
                    print(filas[-1][2:], flush=True)
        escribir(a.salida, filas, modulos)


def escribir(ruta: Path, filas, modulos) -> None:
    cpu = platform.processor() or platform.machine()
    lineas = [
        "# Exactitud de los algoritmos con los conjuntos de ejemplo",
        "",
        f"Generado con `ejemplos/evaluar.py` el {time.strftime('%Y-%m-%d')} en {cpu}, {os.cpu_count()} hilos, sin GPU.",
        "Cada conjunto se importa en un proyecto y se entrena con los parámetros por defecto de cada algoritmo,",
        "reservando el 30 % de los ejemplos de cada clase para validar (no se usan para aprender).",
        "La exactitud es la proporción de esos ejemplos de validación que el modelo clasifica bien.",
        "El tiempo incluye leer los ejemplos, calcular rasgos o embeddings, entrenar y convertir a 8 bits.",
        "",
    ]
    actual = None
    for titulo, resumen, nombre, id_, exact, exact8, tam, seg, nota in filas:
        if titulo != actual:
            actual = titulo
            lineas += ["", f"## {titulo}", "", f"Clases: {resumen}.", "",
                       "| Algoritmo | Módulo | Exactitud | En 8 bits (placa) | Tamaño | Tiempo | Nota |",
                       "| --- | --- | ---: | ---: | ---: | ---: | --- |"]
        if exact is None:
            lineas.append(f"| {nombre} | `{id_}` | falló | | | {seg:.0f} s | {nota} |")
            continue
        e8 = f"{exact8:.0%}" if exact8 is not None else ""
        lineas.append(f"| {nombre} | `{id_}` | {exact:.0%} | {e8} | {tam / 1024:,.0f} KB | {seg:.0f} s | {nota} |"
                      .replace(",", "."))
    ruta.write_text("\n".join(lineas) + "\n", encoding="utf-8")
    print(f"Escrito {ruta}")


if __name__ == "__main__":
    main()
