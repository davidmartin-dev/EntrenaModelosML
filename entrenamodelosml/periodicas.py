"""Tareas periódicas del servidor web: caducidad de proyectos y limpieza de restos (cada hora), copia de seguridad
diaria (a la hora configurada) y consulta de la última versión publicada (una vez al día). Corren en un hilo del
proceso de `servir`.

Los ajustes se leen en cada vuelta, así que los cambios del panel valen sin reiniciar.
"""

from __future__ import annotations

import logging
import shutil
import threading
import time
from datetime import datetime
from pathlib import Path

from . import ajustes, auditoria, caducidad, cola, copias, versiones
from .config import Config
from .modelos import ahora

registro = logging.getLogger("entrenamodelosml.periodicas")

INTERVALO = 60  # segundos entre vueltas
CADA_CADUCIDAD = 3600
RESTOS_TRAS = 86400  # antigüedad de los archivos temporales que se borran


def toca_copia(cfg: Config, momento: datetime, ultima: datetime | None) -> bool:
    """¿Hay que hacer la copia diaria? A partir de la hora elegida, una vez al día."""
    if not cfg.copias_diarias or momento.hour < cfg.copias_hora:
        return False
    return ultima is None or ultima.date() < momento.date()


def _ultima_copia(cfg: Config) -> datetime | None:
    hechas = [c for c in copias.listar(cfg) if not c["en_curso"]]
    return datetime.fromisoformat(hechas[0]["fecha"]) if hechas else None


def limpiar(cfg: Config, s) -> None:
    """Borra lo que deja a medias un corte de luz o una parada a la fuerza, pasado un día."""
    limite = time.time() - RESTOS_TRAS
    cola.limpiar_restos(s, cfg, limite)
    tmp = Path(cfg.datos) / "tmp"
    sobran = [x for x in tmp.iterdir() if x.name != "operaciones"] if tmp.is_dir() else []
    sobran += (Path(cfg.datos) / "copias").rglob("*.zip.parcial")
    for x in sobran:
        try:
            if x.stat().st_mtime < limite:
                shutil.rmtree(x) if x.is_dir() else x.unlink()
        except OSError as e:
            registro.warning("No se puede borrar %s: %s", x, e)


def vuelta(cfg: Config, fabrica, motor, estado: dict) -> None:
    with fabrica() as s:
        ajustes.aplicar(cfg, s)
    momento = ahora()
    # Sin mirar los días de la instalación: un centro puede tener los suyos aunque aquí estén desactivados.
    if estado.get("caducidad") is None or (momento - estado["caducidad"]).total_seconds() >= CADA_CADUCIDAD:
        estado["caducidad"] = momento
        with fabrica() as s:
            caducidad.aplicar(cfg, s, momento)
            limpiar(cfg, s)
    auditoria.podar(cfg.carpeta_registros, cfg.auditoria_conservar_meses, momento)
    # Las copias llevan la hora local del servidor (la que ve el administrador).
    local = datetime.now()
    if toca_copia(cfg, local, _ultima_copia(cfg)):
        try:
            ruta = copias.crear(cfg, motor)
        except Exception:
            auditoria.registrar(cfg.carpeta_registros, "copia_creada", False, error="error.inesperado")
            raise
        auditoria.registrar(cfg.carpeta_registros, "copia_creada", elemento=ruta.name)
        copias.podar(cfg, cfg.copias_conservar)


def arrancar(cfg: Config, fabrica, motor) -> threading.Event:
    parar = threading.Event()
    estado: dict = {}

    def bucle():
        while not parar.wait(INTERVALO):
            for tarea in (lambda: vuelta(cfg, fabrica, motor, estado), lambda: versiones.revisar(cfg, estado, ahora())):
                try:
                    tarea()
                except Exception:
                    registro.exception("Error en las tareas periódicas")

    threading.Thread(target=bucle, daemon=True, name="periodicas").start()
    return parar
