"""Progreso de las operaciones largas que no van por la cola (importar y exportar .zip).

La web inventa un identificador de operación (`op`), lo manda con la petición y, mientras
espera la respuesta, pregunta por GET /api/operaciones/{op} cuánto lleva. El progreso se
guarda en un archivo pequeño en `datos/tmp/operaciones/` para que funcione aunque la web
se ejecute en varios procesos.
"""

from __future__ import annotations

import json
import os
import re
import time
from pathlib import Path

from .config import Config

PATRON = re.compile(r"^[a-f0-9]{16,64}$")
INTERVALO = 0.25  # segundos mínimos entre dos escrituras
CADUCIDAD = 3600  # los archivos olvidados se borran al cabo de una hora


def carpeta(cfg: Config) -> Path:
    return cfg.datos / "tmp" / "operaciones"


def ruta(cfg: Config, op: str | None) -> Path | None:
    if not op or not PATRON.match(op):
        return None
    return carpeta(cfg) / f"{op}.json"


class Avance:
    """Se llama con (hechos, total, fase). Sin identificador válido no hace nada."""

    def __init__(self, cfg: Config, op: str | None):
        self.ruta = ruta(cfg, op)
        self._ultimo = 0.0
        self._fase = None
        if self.ruta is not None:
            self.ruta.parent.mkdir(parents=True, exist_ok=True)
            _limpiar_antiguos(self.ruta.parent)

    def __call__(self, hechos: int, total: int, fase: str = "procesando") -> None:
        if self.ruta is None:
            return
        ahora = time.monotonic()
        if hechos < total and fase == self._fase and ahora - self._ultimo < INTERVALO:
            return  # un cambio de fase se escribe siempre
        self._ultimo = ahora
        self._fase = fase
        temporal = self.ruta.with_suffix(".tmp")
        temporal.write_text(json.dumps({"hechos": hechos, "total": total, "fase": fase}), encoding="utf-8")
        os.replace(temporal, self.ruta)

    def terminar(self) -> None:
        if self.ruta is not None:
            self.ruta.unlink(missing_ok=True)


def leer(cfg: Config, op: str) -> dict | None:
    r = ruta(cfg, op)
    if r is None or not r.exists():
        return None
    try:
        return json.loads(r.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def _limpiar_antiguos(base: Path) -> None:
    limite = time.time() - CADUCIDAD
    for f in base.glob("*.json"):
        try:
            if f.stat().st_mtime < limite:
                f.unlink()
        except OSError:
            pass
