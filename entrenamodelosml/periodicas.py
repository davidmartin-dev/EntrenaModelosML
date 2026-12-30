"""Tareas periódicas del servidor web: caducidad de proyectos (cada hora) y copia de seguridad
diaria (a la hora configurada), y consulta de la última versión publicada (una vez al día). Corren en un hilo del proceso de `servir`.

Los ajustes se leen en cada vuelta, así que los cambios del panel valen sin reiniciar.
"""

from __future__ import annotations

import logging
import threading
from datetime import datetime

from . import ajustes, auditoria, caducidad, copias, versiones
from .config import Config
from .modelos import ahora

registro = logging.getLogger("entrenamodelosml.periodicas")

INTERVALO = 60  # segundos entre vueltas
CADA_CADUCIDAD = 3600


def toca_copia(cfg: Config, momento: datetime, ultima: datetime | None) -> bool:
    """¿Hay que hacer la copia diaria? A partir de la hora elegida, una vez al día."""
    if not cfg.copias_diarias or momento.hour < cfg.copias_hora:
        return False
    return ultima is None or ultima.date() < momento.date()


def _ultima_copia(cfg: Config) -> datetime | None:
    hechas = [c for c in copias.listar(cfg) if not c["en_curso"]]
    return datetime.fromisoformat(hechas[0]["fecha"]) if hechas else None


def vuelta(cfg: Config, fabrica, motor, estado: dict) -> None:
    with fabrica() as s:
        ajustes.aplicar(cfg, s)
    momento = ahora()
    if (cfg.caducidad_archivar_dias or cfg.caducidad_borrar_dias) and \
            (estado.get("caducidad") is None or (momento - estado["caducidad"]).total_seconds() >= CADA_CADUCIDAD):
        estado["caducidad"] = momento
        with fabrica() as s:
            caducidad.aplicar(cfg, s, momento)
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
