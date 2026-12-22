"""Ajustes que el administrador cambia desde el panel y perfil de recursos del servidor.

config.toml da los valores iniciales; lo que se guarda desde el panel (tabla `ajustes`) tiene
prioridad. `aplicar()` copia los ajustes guardados sobre el objeto Config del proceso: el servidor
web lo hace al arrancar y al guardar; `servir` y `trabajador`, antes de lanzar los trabajadores.
"""

from __future__ import annotations

import os
import shutil
import subprocess
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.orm import Session

from .config import Config
from .modelos import Ajuste

# Perfiles de recursos: lo que cambia con el tamaño del servidor. Los trabajadores se calculan
# aparte con los núcleos y la memoria (ver recomendacion()).
PERFILES = {
    "pequeno": {"max_epocas": 100, "cuota_proyecto_mb": 200, "pruebas_max_entradas": 10},
    "medio": {"max_epocas": 200, "cuota_proyecto_mb": 500, "pruebas_max_entradas": 20},
    "grande": {"max_epocas": 0, "cuota_proyecto_mb": 1000, "pruebas_max_entradas": 30},
}

# Ajustes que se pueden cambiar desde el panel: clave -> (atributo de Config, tipo, mínimo, máximo).
NUMERICOS = {
    "trabajadores": ("trabajadores", int, 1, 32),
    "max_epocas": ("max_epocas", int, 0, 100_000),
    "cuota_proyecto_mb": ("cuota_proyecto_mb", int, 10, 1_000_000),
    "pruebas_max_entradas": ("pruebas_max_entradas", int, 1, 200),
    "caducidad_archivar_dias": ("caducidad_archivar_dias", int, 0, 3650),
    "caducidad_borrar_dias": ("caducidad_borrar_dias", int, 0, 3650),
    "copias_conservar": ("copias_conservar", int, 1, 365),
    "copias_hora": ("copias_hora", int, 0, 23),
}
BOOLEANOS = {"copias_diarias": "copias_diarias"}
LISTAS = {"exportadores_deshabilitados": "exportadores_deshabilitados"}
TEXTOS = {"perfil": "perfil"}

# Ajustes que solo cambian al reiniciar los trabajadores.
AL_REINICIAR = {"trabajadores"}


def _valor(clave: str, valor):
    if clave in NUMERICOS:
        _, tipo, minimo, maximo = NUMERICOS[clave]
        v = tipo(valor)
        if not minimo <= v <= maximo:
            raise ValueError(f"{clave}: {minimo}..{maximo}")
        return v
    if clave in BOOLEANOS:
        if not isinstance(valor, bool):
            raise ValueError(clave)
        return valor
    if clave in LISTAS:
        if not isinstance(valor, list) or not all(isinstance(x, str) and len(x) <= 64 for x in valor):
            raise ValueError(clave)
        return sorted(set(valor))
    if clave in TEXTOS:
        if valor not in (*PERFILES, "personalizado"):
            raise ValueError(clave)
        return valor
    raise KeyError(clave)


def guardados(s: Session) -> dict:
    return {a.clave: a.valor for a in s.scalars(select(Ajuste))}


def aplicar(cfg: Config, s: Session) -> None:
    """Copia sobre cfg los ajustes guardados (los que no se entiendan se ignoran)."""
    for clave, valor in guardados(s).items():
        atributo = {**{k: v[0] for k, v in NUMERICOS.items()}, **BOOLEANOS, **LISTAS, **TEXTOS}.get(clave)
        if atributo is None:
            continue
        try:
            setattr(cfg, atributo, _valor(clave, valor))
        except (ValueError, TypeError, KeyError):
            continue


def cargar_en(cfg: Config) -> None:
    """Para las órdenes de consola: lee los ajustes guardados si la base de datos ya existe."""
    from .db import crear_motor, fabrica_sesiones
    try:
        with fabrica_sesiones(crear_motor(cfg.url_bd))() as s:
            aplicar(cfg, s)
    except Exception:  # sin base de datos todavía: valen los de config.toml
        pass


def guardar(cfg: Config, s: Session, cambios: dict, autor: str) -> list[str]:
    """Valida y guarda; devuelve las claves que solo se aplican al reiniciar."""
    validos = {clave: _valor(clave, valor) for clave, valor in cambios.items()}
    for clave, valor in validos.items():
        a = s.get(Ajuste, clave)
        if a is None:
            s.add(Ajuste(clave=clave, valor=valor, cambiado_por=autor))
        else:
            a.valor, a.cambiado_por = valor, autor
    s.flush()
    aplicar(cfg, s)
    return sorted(set(validos) & AL_REINICIAR)


def actuales(cfg: Config) -> dict:
    return {**{k: getattr(cfg, v[0]) for k, v in NUMERICOS.items()},
            **{k: getattr(cfg, v) for k, v in BOOLEANOS.items()},
            **{k: list(getattr(cfg, v)) for k, v in LISTAS.items()},
            **{k: getattr(cfg, v) for k, v in TEXTOS.items()}}


# --- Recursos del servidor y perfil recomendado ----------------------------------------------

def _meminfo() -> dict[str, int]:
    datos = {}
    try:
        for linea in Path("/proc/meminfo").read_text().splitlines():
            clave, valor = linea.split(":", 1)
            datos[clave] = int(valor.split()[0]) * 1024
    except (OSError, ValueError):
        pass
    return datos


def gpu() -> str:
    """Nombre de la GPU NVIDIA si hay nvidia-smi, o cadena vacía."""
    if not shutil.which("nvidia-smi"):
        return ""
    try:
        r = subprocess.run(["nvidia-smi", "--query-gpu=name", "--format=csv,noheader"], capture_output=True,
                           text=True, timeout=10)
        return r.stdout.strip().splitlines()[0] if r.returncode == 0 and r.stdout.strip() else ""
    except (OSError, subprocess.TimeoutExpired):
        return ""


def _limite_cgroup() -> int | None:
    """Límite de memoria del contenedor (Docker --memory, systemd MemoryMax), si lo hay."""
    for ruta in ("/sys/fs/cgroup/memory.max", "/sys/fs/cgroup/memory/memory.limit_in_bytes"):
        try:
            valor = Path(ruta).read_text().strip()
        except OSError:
            continue
        if valor.isdigit() and int(valor) < 1 << 60:
            return int(valor)
    return None


def _hilos() -> int:
    """Hilos que puede usar este proceso: los del equipo o los que deja el contenedor (--cpus)."""
    hilos = len(os.sched_getaffinity(0)) if hasattr(os, "sched_getaffinity") else (os.cpu_count() or 1)
    try:
        cuota, periodo = Path("/sys/fs/cgroup/cpu.max").read_text().split()
        if cuota != "max":
            hilos = min(hilos, max(1, round(int(cuota) / int(periodo))))
    except (OSError, ValueError):
        pass
    return max(1, hilos)


def recursos() -> dict:
    ram = _meminfo().get("MemTotal", 0)
    limite = _limite_cgroup()
    if limite and (not ram or limite < ram):
        ram = limite
    return {"hilos": _hilos(), "ram": ram, "gpu": gpu()}


def recomendacion(r: dict | None = None) -> dict:
    """Perfil y trabajadores recomendados para los recursos del servidor."""
    r = r or recursos()
    ram_gb = r["ram"] / 1024 ** 3
    perfil = "pequeno" if ram_gb < 7.5 or r["hilos"] < 4 else ("grande" if ram_gb >= 31 and r["hilos"] >= 12
                                                                 else "medio")
    # Cada trabajador usa unos 2 hilos y hasta unos 3-4 GB con las redes de TensorFlow.
    trabajadores = max(1, min(8, r["hilos"] // 2, int(ram_gb // 4)))
    return {"perfil": perfil, "trabajadores": trabajadores, **PERFILES[perfil]}
