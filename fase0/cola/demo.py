"""Simulación de un aula: 30 proyectos encolados a la vez.

Uso:  python demo.py [--trabajadores 3] [--escala 0.002]

Los "entrenamientos" son simulados (esperas), con una duración real un 40 %
mayor que la declarada por el módulo para comprobar que la calibración corrige
la estimación. Comprueba también pausar, reanudar, cancelar en cola, cancelar
en ejecución y la cancelación forzada de un módulo que no obedece.
"""

from __future__ import annotations

import argparse
import multiprocessing as mp
import random
import statistics
import tempfile
import time
from pathlib import Path

from cola import Coste, Cola, bucle_trabajador

ESCALA = 0.002          # segundos reales por muestra y época
DESVIO_REAL = 1.4       # el módulo subestima su coste un 40 %


def entrenamiento_simulado(params, checkpoint, control):
    epocas = params["epocas"]
    por_epoca = params["muestras"] * ESCALA * DESVIO_REAL
    inicio = checkpoint["epoca"] if checkpoint else 0
    for epoca in range(inicio, epocas):
        time.sleep(por_epoca)
        orden = control.paso((epoca + 1) / epocas, f"época {epoca + 1}/{epocas}")
        if orden == "cancelar":
            return {"estado": "cancelado"}
        if orden == "pausar":
            return {"estado": "pausado", "checkpoint": {"epoca": epoca + 1}}
    return {"estado": "terminado"}


def entrenamiento_desobediente(params, checkpoint, control):
    while True:  # nunca consulta la orden de cancelar
        time.sleep(0.1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--trabajadores", type=int, default=3)
    ap.add_argument("--proyectos", type=int, default=30)
    args = ap.parse_args()

    costes = {
        "imagen_cabeza": Coste(fijo=0.0, por_muestra_epoca=ESCALA),
        "desobediente": Coste(fijo=1.0, por_muestra_epoca=0.0),
    }
    funciones = {"imagen_cabeza": entrenamiento_simulado, "desobediente": entrenamiento_desobediente}
    bd = Path(tempfile.mkdtemp()) / "cola.sqlite"
    cola = Cola(bd, costes, args.trabajadores)
    random.seed(1)

    # Ronda de calibración: 6 trabajos previos (como los de una clase anterior).
    previos = [cola.encolar(f"previo{i}", "imagen_cabeza", random.randint(40, 120), 10) for i in range(6)]
    parar = mp.Event()
    procesos = [mp.Process(target=bucle_trabajador, args=(bd, costes, funciones, parar))
                for _ in range(args.trabajadores)]
    for p in procesos:
        p.start()
    while any(cola.estado(i)["estado"] != "terminado" for i in previos):
        time.sleep(0.05)
    print(f"Factor de calibración tras 6 trabajos: {cola.factor('imagen_cabeza'):.2f} (real {DESVIO_REAL})")

    # Clase completa: 30 proyectos de alumnos.
    t0 = time.time()
    ids = [cola.encolar(f"alumno{i:02d}", "imagen_cabeza", random.randint(40, 120), 10)
           for i in range(args.proyectos)]
    prevision = cola.previsiones()
    ultimo = max(fin for _, fin in prevision.values()) - t0
    print(f"{args.proyectos} proyectos encolados con {args.trabajadores} trabajadores; "
          f"fin previsto de la cola: {ultimo:.1f} s")

    # Acciones de control.
    cola.cancelar(ids[-1])                                   # cancelar en cola
    rebelde = cola.encolar("alumno_rebelde", "desobediente", 1, 1, prioridad=10)
    while cola.estado(ids[0])["estado"] != "ejecutando":
        time.sleep(0.01)
    time.sleep(0.1)
    cola.pausar(ids[0])                                      # pausar en ejecución
    while cola.estado(rebelde)["estado"] != "ejecutando":
        time.sleep(0.01)
    cola.cancelar(rebelde)                                   # forzada
    while cola.estado(ids[1])["estado"] != "ejecutando":
        time.sleep(0.01)
    cola.cancelar(ids[1])                                    # cooperativa
    while cola.estado(ids[0])["estado"] != "pausado":
        time.sleep(0.01)
    progreso_pausa = cola.estado(ids[0])["progreso"]
    cola.reanudar(ids[0])

    finales = ("terminado", "cancelado", "fallido")
    while any(cola.estado(i)["estado"] not in finales for i in ids + [rebelde]):
        time.sleep(0.05)
    parar.set()
    for p in procesos:
        p.join()
    duracion = time.time() - t0

    errores_inicio, errores_duracion = [], []
    for i in ids[2:-1]:
        t = cola.estado(i)
        ini_prev, fin_prev = prevision[i]
        errores_inicio.append(abs(t["iniciado"] - ini_prev))
        real = t["terminado"] - t["iniciado"]
        errores_duracion.append(abs(real - t["duracion_estimada"]) / real)

    print(f"Cola completada en {duracion:.1f} s")
    print(f"Pausado al {progreso_pausa:.0%} y reanudado: {cola.estado(ids[0])['estado']}")
    print(f"Cancelado en cola: {cola.estado(ids[-1])['estado']}")
    print(f"Cancelado en ejecución: {cola.estado(ids[1])['estado']}")
    print(f"Módulo desobediente: {cola.estado(rebelde)['estado']} ({cola.estado(rebelde)['mensaje']})")
    print(f"Error medio de duración estimada: {statistics.mean(errores_duracion):.0%}")
    print(f"Error medio de hora de inicio: {statistics.mean(errores_inicio):.2f} s "
          f"sobre una cola de {duracion:.1f} s")


if __name__ == "__main__":
    main()
