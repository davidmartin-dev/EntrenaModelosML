"""Caducidad de proyectos (protección de datos): los proyectos sin uso se archivan y, tiempo
después, se borran definitivamente con sus ejemplos y modelos.

- Se archivan los proyectos sin entrar nadie desde hace `caducidad_archivar_dias` (cuenta desde la
  creación si nunca se entró). Archivar se puede deshacer.
- Se borran los proyectos archivados desde hace `caducidad_borrar_dias`. No se puede deshacer.
- 0 desactiva cada paso. Un proyecto con un entrenamiento en marcha o en cola no se toca.
- Cada centro puede fijar sus propios días (ADR 0015); si no, valen los de la instalación.

`revisar()` dice qué se haría; `aplicar()` lo hace. Las tareas periódicas lo aplican cada hora.
"""

from __future__ import annotations

import logging
from datetime import datetime, timedelta

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from .almacen import borrar_carpeta_proyecto
from .config import Config
from . import auditoria, centros, cola
from .modelos import ESTADOS_ACTIVOS, Centro, Proyecto, Sesion, Trabajo, ahora

registro = logging.getLogger("entrenamodelosml.caducidad")


def _ocupados(s: Session) -> set[int]:
    return set(s.scalars(select(Trabajo.proyecto_id).where(Trabajo.estado.in_(ESTADOS_ACTIVOS),
                                                           Trabajo.proyecto_id.is_not(None))))


def revisar(cfg: Config, s: Session, momento: datetime | None = None,
            archivar_dias: int | None = None, borrar_dias: int | None = None,
            centro_id: int | None = None) -> dict:
    """{"archivar": [Proyecto], "borrar": [Proyecto]} con los ajustes dados para la instalación (o
    los actuales). Los centros con días propios usan los suyos. `centro_id` limita a un centro."""
    momento = momento or ahora()
    base_archivar = cfg.caducidad_archivar_dias if archivar_dias is None else archivar_dias
    base_borrar = cfg.caducidad_borrar_dias if borrar_dias is None else borrar_dias
    ocupados = _ocupados(s)
    archivar, borrar = [], []
    q = select(Centro).order_by(Centro.id)
    if centro_id is not None:
        q = q.where(Centro.id == centro_id)
    for c in s.scalars(q):
        propios = centros.ajustes(c)
        dias_archivar = propios.get("caducidad_archivar_dias", base_archivar)
        dias_borrar = propios.get("caducidad_borrar_dias", base_borrar)
        del_centro = select(Proyecto).where(Proyecto.centro_id == c.id).order_by(Proyecto.id)
        if dias_archivar:
            limite = momento - timedelta(days=dias_archivar)
            for p in s.scalars(del_centro.where(Proyecto.archivado.is_(False))):
                if p.id not in ocupados and (p.ultimo_acceso or p.creado) < limite:
                    archivar.append(p)
        if dias_borrar:
            limite = momento - timedelta(days=dias_borrar)
            for p in s.scalars(del_centro.where(Proyecto.archivado.is_(True))):
                if p.id not in ocupados and (p.archivado_el or p.actualizado or p.creado) < limite:
                    borrar.append(p)
    return {"archivar": archivar, "borrar": borrar}


def aplicar(cfg: Config, s: Session, momento: datetime | None = None) -> dict:
    """Archiva y borra lo que toca. Devuelve los nombres de los proyectos afectados."""
    momento = momento or ahora()
    r = revisar(cfg, s, momento)
    archivados, borrados = [], []
    sucesos = []
    for p in r["archivar"]:
        sucesos.append(("proyecto_archivado", auditoria.de_proyecto(p)))
        p.archivado, p.archivado_el = True, momento
        s.execute(delete(Sesion).where(Sesion.proyecto_id == p.id))
        archivados.append(p.nombre)
    for p in r["borrar"]:
        id_ = p.id
        sucesos.append(("proyecto_borrado", auditoria.de_proyecto(p)))
        borrados.append(p.nombre)
        s.execute(delete(Sesion).where(Sesion.proyecto_id == id_))
        cola.olvidar_proyecto(s, cfg, id_)
        s.delete(p)
        s.flush()
        borrar_carpeta_proyecto(cfg.datos, id_)
    s.commit()
    for tipo, datos in sucesos:
        auditoria.registrar(cfg.carpeta_registros, tipo, **datos)
    if archivados:
        registro.info("Caducidad: archivados %d proyectos sin uso: %s", len(archivados), ", ".join(archivados))
    if borrados:
        registro.info("Caducidad: borrados %d proyectos archivados: %s", len(borrados), ", ".join(borrados))
    return {"archivados": archivados, "borrados": borrados}
