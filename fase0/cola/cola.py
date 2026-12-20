"""Prototipo de cola de trabajos persistente sobre SQLite (fase 0).

Objetivos que valida:
- Encolar entrenamientos sin bloquear peticiones HTTP.
- Estimar la hora de inicio y la duración de cada trabajo.
- Reparto justo entre proyectos (máximo 1 trabajo en ejecución por proyecto).
- Cancelar siempre (cooperativo y, si no responde, forzado).
- Pausar al final de una época guardando un punto de control y reanudar después.

Solo usa la biblioteca estándar. La versión definitiva usará SQLAlchemy para
funcionar también con MySQL, pero la lógica es la misma.
"""

from __future__ import annotations

import json
import multiprocessing as mp
import os
import sqlite3
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Callable

ESTADOS_ACTIVOS = ("ejecutando", "cancelando", "pausando")

ESQUEMA = """
CREATE TABLE IF NOT EXISTS trabajos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    proyecto TEXT NOT NULL,
    algoritmo TEXT NOT NULL,
    params TEXT NOT NULL,
    estado TEXT NOT NULL DEFAULT 'en_cola',
    prioridad INTEGER NOT NULL DEFAULT 0,
    creado REAL NOT NULL,
    iniciado REAL,
    terminado REAL,
    progreso REAL NOT NULL DEFAULT 0,
    mensaje TEXT,
    duracion_estimada REAL NOT NULL,
    checkpoint TEXT,
    pid INTEGER,
    latido REAL
);
CREATE TABLE IF NOT EXISTS calibracion (
    algoritmo TEXT PRIMARY KEY,
    factor REAL NOT NULL,
    muestras INTEGER NOT NULL
);
"""


# ---------------------------------------------------------------------------
# Modelo de coste: cada módulo declara una fórmula y la cola la corrige con
# la duración real de los trabajos anteriores (media móvil del cociente).
# ---------------------------------------------------------------------------

@dataclass
class Coste:
    fijo: float          # segundos de preparación (cargar datos, modelo base)
    por_muestra_epoca: float

    def estimar(self, muestras: int, epocas: int) -> float:
        return self.fijo + self.por_muestra_epoca * muestras * epocas


class Cola:
    def __init__(self, ruta_bd: str | Path, costes: dict[str, Coste], trabajadores: int):
        self.ruta = str(ruta_bd)
        self.costes = costes
        self.trabajadores = trabajadores
        with self._con() as con:
            con.executescript(ESQUEMA)

    def _con(self) -> sqlite3.Connection:
        con = sqlite3.connect(self.ruta, timeout=30, isolation_level=None)
        con.row_factory = sqlite3.Row
        con.execute("PRAGMA journal_mode=WAL")
        return con

    # -- estimación --------------------------------------------------------

    def factor(self, algoritmo: str) -> float:
        with self._con() as con:
            fila = con.execute("SELECT factor FROM calibracion WHERE algoritmo=?", (algoritmo,)).fetchone()
        return fila["factor"] if fila else 1.0

    def _calibrar(self, con: sqlite3.Connection, algoritmo: str, estimada_bruta: float, real: float) -> None:
        cociente = real / max(estimada_bruta, 1e-6)
        fila = con.execute("SELECT factor, muestras FROM calibracion WHERE algoritmo=?", (algoritmo,)).fetchone()
        if fila is None:
            con.execute("INSERT INTO calibracion VALUES (?,?,1)", (algoritmo, cociente))
        else:
            alfa = 0.3
            nuevo = (1 - alfa) * fila["factor"] + alfa * cociente
            con.execute("UPDATE calibracion SET factor=?, muestras=muestras+1 WHERE algoritmo=?", (nuevo, algoritmo))

    def encolar(self, proyecto: str, algoritmo: str, muestras: int, epocas: int, prioridad: int = 0) -> int:
        bruta = self.costes[algoritmo].estimar(muestras, epocas)
        estimada = bruta * self.factor(algoritmo)
        params = json.dumps({"muestras": muestras, "epocas": epocas, "estimada_bruta": bruta})
        with self._con() as con:
            cur = con.execute(
                "INSERT INTO trabajos (proyecto, algoritmo, params, prioridad, creado, duracion_estimada)"
                " VALUES (?,?,?,?,?,?)",
                (proyecto, algoritmo, params, prioridad, time.time(), estimada),
            )
            return cur.lastrowid

    def previsiones(self, ahora: float | None = None) -> dict[int, tuple[float, float]]:
        """Simula el reparto de la cola entre los trabajadores.

        Devuelve {id: (inicio_estimado, fin_estimado)} en tiempo absoluto.
        """
        ahora = ahora or time.time()
        with self._con() as con:
            activos = con.execute(
                f"SELECT * FROM trabajos WHERE estado IN {ESTADOS_ACTIVOS}"
            ).fetchall()
            en_cola = self._orden_cola(con)
        libres = []
        proyecto_fin: dict[str, float] = {}
        resultado = {}
        for t in activos:
            restante = t["duracion_estimada"] * (1 - t["progreso"])
            fin = ahora + restante
            libres.append(fin)
            proyecto_fin[t["proyecto"]] = fin
            resultado[t["id"]] = (t["iniciado"], fin)
        libres += [ahora] * max(0, self.trabajadores - len(libres))
        libres.sort()
        for t in en_cola:
            libres.sort()
            inicio = max(libres[0], proyecto_fin.get(t["proyecto"], ahora))
            restante = t["duracion_estimada"] * (1 - t["progreso"])
            fin = inicio + restante
            libres[0] = fin
            proyecto_fin[t["proyecto"]] = fin
            resultado[t["id"]] = (inicio, fin)
        return resultado

    def _orden_cola(self, con: sqlite3.Connection) -> list[sqlite3.Row]:
        # Reparto justo: primero la prioridad, después el orden de llegada.
        # Un proyecto con un trabajo en marcha no puede empezar otro.
        return con.execute(
            "SELECT * FROM trabajos WHERE estado='en_cola' ORDER BY prioridad DESC, creado, id"
        ).fetchall()

    # -- control desde la web -------------------------------------------------

    def estado(self, id_: int) -> sqlite3.Row:
        with self._con() as con:
            return con.execute("SELECT * FROM trabajos WHERE id=?", (id_,)).fetchone()

    def cancelar(self, id_: int) -> None:
        with self._con() as con:
            con.execute("UPDATE trabajos SET estado='cancelado', terminado=? WHERE id=? AND estado IN ('en_cola','pausado')",
                        (time.time(), id_))
            con.execute("UPDATE trabajos SET estado='cancelando' WHERE id=? AND estado='ejecutando'", (id_,))

    def pausar(self, id_: int) -> None:
        with self._con() as con:
            con.execute("UPDATE trabajos SET estado='pausado' WHERE id=? AND estado='en_cola'", (id_,))
            con.execute("UPDATE trabajos SET estado='pausando' WHERE id=? AND estado='ejecutando'", (id_,))

    def reanudar(self, id_: int) -> None:
        with self._con() as con:
            con.execute("UPDATE trabajos SET estado='en_cola' WHERE id=? AND estado='pausado'", (id_,))

    # -- lado del trabajador --------------------------------------------------

    def reclamar(self, pid: int) -> sqlite3.Row | None:
        with self._con() as con:
            con.execute("BEGIN IMMEDIATE")
            ocupados = {r["proyecto"] for r in con.execute(
                f"SELECT proyecto FROM trabajos WHERE estado IN {ESTADOS_ACTIVOS}")}
            elegido = None
            for t in self._orden_cola(con):
                if t["proyecto"] not in ocupados:
                    elegido = t
                    break
            if elegido is None:
                con.execute("COMMIT")
                return None
            con.execute(
                "UPDATE trabajos SET estado='ejecutando', iniciado=COALESCE(iniciado, ?), pid=?, latido=? WHERE id=?",
                (time.time(), pid, time.time(), elegido["id"]),
            )
            con.execute("COMMIT")
            return con.execute("SELECT * FROM trabajos WHERE id=?", (elegido["id"],)).fetchone()

    def informar(self, id_: int, progreso: float, mensaje: str = "") -> str:
        """El trabajo informa de su progreso y recibe la orden pendiente."""
        with self._con() as con:
            con.execute("UPDATE trabajos SET progreso=?, mensaje=?, latido=? WHERE id=?",
                        (progreso, mensaje, time.time(), id_))
            return con.execute("SELECT estado FROM trabajos WHERE id=?", (id_,)).fetchone()["estado"]

    def finalizar(self, id_: int, estado: str, checkpoint: dict | None = None, mensaje: str = "") -> None:
        with self._con() as con:
            t = con.execute("SELECT * FROM trabajos WHERE id=?", (id_,)).fetchone()
            if estado == "pausado":
                con.execute("UPDATE trabajos SET estado='pausado', checkpoint=?, pid=NULL WHERE id=?",
                            (json.dumps(checkpoint), id_))
                return
            ahora = time.time()
            con.execute("UPDATE trabajos SET estado=?, terminado=?, mensaje=?, pid=NULL WHERE id=?",
                        (estado, ahora, mensaje, id_))
            if estado == "terminado" and not t["checkpoint"]:
                # Solo calibramos con trabajos que no se han pausado.
                params = json.loads(t["params"])
                self._calibrar(con, t["algoritmo"], params["estimada_bruta"], ahora - t["iniciado"])


# ---------------------------------------------------------------------------
# Trabajador: proceso supervisor que lanza cada entrenamiento en un proceso
# hijo, para poder matarlo si no atiende la cancelación.
# ---------------------------------------------------------------------------

class Control:
    """Lo que recibe el módulo de entrenamiento para informar y obedecer."""

    def __init__(self, cola: Cola, id_: int):
        self.cola, self.id = cola, id_

    def paso(self, progreso: float, mensaje: str = "") -> str:
        orden = self.cola.informar(self.id, progreso, mensaje)
        return {"cancelando": "cancelar", "pausando": "pausar"}.get(orden, "seguir")


def _ejecutar_hijo(ruta_bd, costes, id_, funcion):
    cola = Cola(ruta_bd, costes, trabajadores=1)
    t = cola.estado(id_)
    params = json.loads(t["params"])
    checkpoint = json.loads(t["checkpoint"]) if t["checkpoint"] else None
    try:
        resultado = funcion(params, checkpoint, Control(cola, id_))
    except Exception as e:  # noqa: BLE001 - el prototipo registra cualquier fallo
        cola.finalizar(id_, "fallido", mensaje=repr(e))
        return
    if resultado["estado"] == "pausado":
        cola.finalizar(id_, "pausado", checkpoint=resultado["checkpoint"])
    else:
        cola.finalizar(id_, resultado["estado"])


def bucle_trabajador(ruta_bd, costes, funciones: dict[str, Callable], parar: mp.Event,
                     espera_cancelacion: float = 2.0, sondeo: float = 0.05):
    cola = Cola(ruta_bd, costes, trabajadores=1)
    while not parar.is_set():
        t = cola.reclamar(os.getpid())
        if t is None:
            time.sleep(sondeo)
            continue
        hijo = mp.Process(target=_ejecutar_hijo, args=(ruta_bd, costes, t["id"], funciones[t["algoritmo"]]))
        hijo.start()
        cancelado_en = None
        while hijo.is_alive():
            hijo.join(sondeo)
            estado = cola.estado(t["id"])["estado"]
            if estado == "cancelando" and cancelado_en is None:
                cancelado_en = time.time()
            if cancelado_en and time.time() - cancelado_en > espera_cancelacion and hijo.is_alive():
                hijo.kill()  # el módulo no atiende la cancelación: se fuerza
                hijo.join()
                cola.finalizar(t["id"], "cancelado", mensaje="cancelación forzada")
        if cola.estado(t["id"])["estado"] in ESTADOS_ACTIVOS:
            cola.finalizar(t["id"], "fallido", mensaje=f"el proceso terminó con código {hijo.exitcode}")
