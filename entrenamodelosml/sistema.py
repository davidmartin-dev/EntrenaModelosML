"""Estado del servidor para el panel de administración: CPU, memoria, disco, cola, trabajadores
y base de datos. Lee /proc (Linux) sin dependencias; en otros sistemas da lo que puede.

Los trabajadores publican su señal de vida en la tabla `servicios` (latir()), así el panel sabe
cuántos hay en marcha aunque se ejecuten como un servicio aparte.
"""

from __future__ import annotations

import os
import platform
import sys
import time
from datetime import timedelta
from pathlib import Path

from sqlalchemy import delete, func, select
from sqlalchemy.engine import make_url
from sqlalchemy.orm import Session

from . import __version__
from .ajustes import recomendacion, recursos
from .almacen import disco
from .config import Config
from .modelos import ESTADOS_EN_MARCHA, Servicio, Trabajo, ahora

LATIDO = 10            # segundos entre dos señales de vida
LATIDO_PERDIDO = 60    # sin señal desde hace más: el proceso no está en marcha


def latir(s: Session, nombre: str, tipo: str = "trabajador", datos: dict | None = None) -> None:
    sv = s.get(Servicio, nombre)
    if sv is None:
        s.add(Servicio(nombre=nombre, tipo=tipo, datos=datos or {"pid": os.getpid()}))
    else:
        sv.latido = ahora()
        if datos is not None:
            sv.datos = datos
    # Se olvidan los que se pararon a la fuerza hace tiempo.
    s.execute(delete(Servicio).where(Servicio.latido < ahora() - timedelta(hours=1)))
    s.commit()


def despedir(s: Session, nombre: str) -> None:
    s.execute(delete(Servicio).where(Servicio.nombre == nombre))
    s.commit()


def _cpu() -> float | None:
    """Uso de CPU (0-1) en una muestra de 0,3 s, leyendo /proc/stat."""
    def leer():
        partes = Path("/proc/stat").read_text().split("\n", 1)[0].split()[1:]
        v = [int(x) for x in partes]
        return sum(v), v[3] + (v[4] if len(v) > 4 else 0)
    try:
        t1, i1 = leer()
        time.sleep(0.3)
        t2, i2 = leer()
        return round(1 - (i2 - i1) / max(1, t2 - t1), 3)
    except (OSError, ValueError, IndexError):
        return None


def _memoria() -> dict:
    datos = {}
    try:
        for linea in Path("/proc/meminfo").read_text().splitlines():
            clave, valor = linea.split(":", 1)
            datos[clave] = int(valor.split()[0]) * 1024
    except (OSError, ValueError):
        return {}
    return {"total": datos.get("MemTotal", 0), "disponible": datos.get("MemAvailable", 0)}


def _encendido() -> float | None:
    try:
        return float(Path("/proc/uptime").read_text().split()[0])
    except (OSError, ValueError, IndexError):
        return None


def _base_datos(cfg: Config) -> dict:
    url = make_url(cfg.url_bd)
    info = {"motor": url.get_backend_name()}
    if info["motor"] == "sqlite":
        ruta = Path(url.database or "")
        info["archivo"] = str(ruta)
        info["tamano"] = sum(p.stat().st_size for p in ruta.parent.glob(ruta.name + "*") if p.is_file()) \
            if ruta.exists() else 0
    else:
        info.update({"servidor": url.host or "", "base": url.database or "", "usuario": url.username or ""})
    info["prefijo"] = cfg.bd_prefijo
    return info


def estado(cfg: Config, s: Session) -> dict:
    momento = ahora()
    vivos = s.scalars(select(Servicio).where(Servicio.tipo == "trabajador",
                                             Servicio.latido > momento - timedelta(seconds=LATIDO_PERDIDO))).all()
    cola = dict(s.execute(select(Trabajo.estado, func.count()).where(
        Trabajo.estado.in_(("en_cola", "pausado", *ESTADOS_EN_MARCHA))).group_by(Trabajo.estado)).all())
    try:
        carga = os.getloadavg()
    except (OSError, AttributeError):
        carga = None
    r = recursos()
    return {
        "version": __version__,
        "python": sys.version.split()[0],
        "sistema": f"{platform.system()} {platform.release()}",
        "hilos": r["hilos"],
        "gpu": r["gpu"],
        "cpu": _cpu(),
        "carga": [round(x, 2) for x in carga] if carga else None,
        "memoria": _memoria(),
        "disco": disco(cfg.datos),
        "encendido_segundos": _encendido(),
        "base_datos": _base_datos(cfg),
        "trabajadores_configurados": cfg.trabajadores,
        "trabajadores_vivos": len(vivos),
        "trabajadores": [{"nombre": v.nombre, "desde": v.iniciado.isoformat(), "latido": v.latido.isoformat(),
                          "trabajo": (v.datos or {}).get("trabajo")} for v in vivos],
        "cola": {"en_cola": cola.get("en_cola", 0), "pausados": cola.get("pausado", 0),
                 "en_marcha": sum(cola.get(e, 0) for e in ESTADOS_EN_MARCHA)},
        "recomendacion": recomendacion(r),
        "memoria_ram_total": r["ram"],
    }
