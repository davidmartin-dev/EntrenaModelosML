"""Datos agregados para los listados y el panel de seguimiento."""

from __future__ import annotations

from pathlib import Path

from .almacen import Recursos, recursos_proyecto, tiene_instrucciones
from .esquemas import SalidaProyecto, SalidaRecursos
from .modelos import Proyecto


def salida_proyecto(datos: Path, p: Proyecto, recursos: Recursos | None = None) -> SalidaProyecto:
    """Proyecto con sus instrucciones, recursos, grupo y docente."""
    r = recursos if recursos is not None else recursos_proyecto(datos, p.id)
    grupo = p.grupo
    docente = grupo.docente if grupo else None
    return SalidaProyecto.model_validate(p).model_copy(update={
        "tiene_instrucciones": tiene_instrucciones(datos, p.id),
        "recursos": SalidaRecursos(**r.como_dict()),
        "grupo_nombre": grupo.nombre if grupo else None,
        "docente": (docente.nombre or docente.usuario) if docente else None,
        "centro_nombre": p.centro.nombre if p.centro else None,
        "preferencias": {"idioma": docente.idioma, "estilo_base": docente.estilo_base,
                         "estilo_color": docente.estilo_color} if docente else None,
    })


def suma_recursos(datos: Path, proyectos: list[Proyecto]) -> Recursos:
    total = Recursos()
    for p in proyectos:
        total = total + recursos_proyecto(datos, p.id)
    return total
