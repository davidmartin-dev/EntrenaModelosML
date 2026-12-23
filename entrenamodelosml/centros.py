"""Ajustes de cada centro (ADR 0015): cuotas, caducidad y módulos y exportadores deshabilitados.

Los ajustes se guardan en `Centro.ajustes` (JSON). Lo que un centro no fija toma el valor de la
instalación (config.toml y la tabla `ajustes`).
"""

from __future__ import annotations

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from .config import Config
from .modelos import Centro, Modelo, Muestra, Proyecto

MB = 1024 * 1024
CLAVES_ADMIN = ("cuota_centro_mb", "cuota_proyecto_mb")
CLAVES_DIRECTOR = ("caducidad_archivar_dias", "caducidad_borrar_dias")


def ajustes(c: Centro | None) -> dict:
    return dict(c.ajustes or {}) if c is not None else {}


def cuota_centro_mb(c: Centro | None) -> int:
    """Disco total del centro en MB (0 = sin límite)."""
    return int(ajustes(c).get("cuota_centro_mb") or 0)


def cuota_proyecto_mb(cfg: Config, p: Proyecto) -> int:
    """La del proyecto, si no la del centro, si no la de la instalación."""
    return int(p.cuota_mb or ajustes(p.centro).get("cuota_proyecto_mb") or cfg.cuota_proyecto_mb)


def ocupado(s: Session, centro_id: int) -> int:
    """Bytes de ejemplos (también en la papelera) y modelos de todos los proyectos del centro."""
    ids = select(Proyecto.id).where(Proyecto.centro_id == centro_id)
    ejemplos = s.scalar(select(func.coalesce(func.sum(Muestra.bytes), 0)).where(Muestra.proyecto_id.in_(ids)))
    modelos = s.scalar(select(func.coalesce(func.sum(Modelo.bytes), 0)).where(Modelo.proyecto_id.in_(ids)))
    return int(ejemplos) + int(modelos)


def caducidad(cfg: Config, c: Centro | None) -> tuple[int, int]:
    """Días para archivar y para borrar en el centro (0 = nunca)."""
    a = ajustes(c)
    archivar = a.get("caducidad_archivar_dias")
    borrar = a.get("caducidad_borrar_dias")
    return (cfg.caducidad_archivar_dias if archivar is None else int(archivar),
            cfg.caducidad_borrar_dias if borrar is None else int(borrar))


def modulos_deshabilitados(c: Centro | None) -> set[str]:
    return set(ajustes(c).get("modulos_deshabilitados") or [])


def exportadores_deshabilitados(cfg: Config, c: Centro | None) -> list[str]:
    """Los deshabilitados en la instalación y, además, los del centro."""
    return sorted(set(cfg.exportadores_deshabilitados) | set(ajustes(c).get("exportadores_deshabilitados") or []))


def cambiar(c: Centro, cambios: dict) -> None:
    """Guarda ajustes del centro. None quita el ajuste (vuelve el de la instalación)."""
    a = ajustes(c)
    for clave, valor in cambios.items():
        if valor is None:
            a.pop(clave, None)
        else:
            a[clave] = valor
    c.ajustes = a  # asignar un dict nuevo para que SQLAlchemy vea el cambio


def cambiar_lista(c: Centro, clave: str, id_: str, deshabilitar: bool) -> None:
    lista = set(ajustes(c).get(clave) or [])
    (lista.add if deshabilitar else lista.discard)(id_)
    cambiar(c, {clave: sorted(lista)})
