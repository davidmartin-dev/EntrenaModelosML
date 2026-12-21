"""Panel de seguimiento: resumen adaptado al rol (administrador o docente).

La cola de entrenamientos se añadirá a este panel en la fase 3.
"""

from __future__ import annotations

from datetime import timedelta

from fastapi import APIRouter, Depends, Request
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from ..almacen import Recursos, disco, recursos_proyecto
from ..dependencias import bd, docente
from ..informes import salida_proyecto
from ..modelos import Grupo, IntentoAcceso, Proyecto, Sesion, Usuario, ahora

router = APIRouter(prefix="/api", tags=["panel"])

DIAS_INACTIVO = 14
LIMITE_LISTAS = 8


@router.get("/panel")
def panel(request: Request, yo: Usuario = Depends(docente), s: Session = Depends(bd)):
    datos = request.app.state.config.datos
    es_admin = yo.rol == "admin"
    momento = ahora()

    q_grupos = select(Grupo)
    q_proyectos = select(Proyecto)
    if not es_admin:
        q_grupos = q_grupos.where(Grupo.docente_id == yo.id)
        q_proyectos = q_proyectos.join(Grupo).where(Grupo.docente_id == yo.id)
    grupos = s.scalars(q_grupos).all()
    proyectos = s.scalars(q_proyectos).all()
    ids = [p.id for p in proyectos]

    recursos = {p.id: recursos_proyecto(datos, p.id) for p in proyectos}
    total = Recursos()
    for r in recursos.values():
        total = total + r

    sesiones_alumnado = 0
    if ids:
        sesiones_alumnado = s.scalar(select(func.count(func.distinct(Sesion.proyecto_id)))
                                     .where(Sesion.proyecto_id.in_(ids), Sesion.expira > momento))

    activos = [p for p in proyectos if not p.archivado]
    limite_inactivo = momento - timedelta(days=DIAS_INACTIVO)
    recientes = sorted((p for p in activos if p.ultimo_acceso), key=lambda p: p.ultimo_acceso, reverse=True)
    sin_actividad = [p for p in activos if not p.ultimo_acceso or p.ultimo_acceso < limite_inactivo]
    mas_pesados = sorted(proyectos, key=lambda p: recursos[p.id].bytes, reverse=True)

    def lista(ps):
        return [salida_proyecto(datos, p, recursos[p.id]) for p in ps[:LIMITE_LISTAS]]

    resultado = {
        "rol": yo.rol,
        "grupos": len(grupos),
        "grupos_activos": sum(1 for g in grupos if g.activo),
        "proyectos": len(proyectos),
        "proyectos_archivados": len(proyectos) - len(activos),
        "proyectos_alumnado": sum(1 for p in proyectos if p.creado_por == "alumnado"),
        "proyectos_con_sesion": sesiones_alumnado,
        "recursos": total.como_dict(),
        "dias_inactivo": DIAS_INACTIVO,
        "actividad_reciente": lista(recientes),
        "sin_actividad": lista(sin_actividad),
        "num_sin_actividad": len(sin_actividad),
        "mas_pesados": lista([p for p in mas_pesados if recursos[p.id].bytes > 0]),
    }

    if es_admin:
        hace_un_dia = momento - timedelta(days=1)
        fallidos = s.execute(select(IntentoAcceso.identidad, func.count())
                             .where(IntentoAcceso.exito.is_(False), IntentoAcceso.momento > hace_un_dia)
                             .group_by(IntentoAcceso.identidad)
                             .order_by(func.count().desc())).all()
        resultado.update({
            "docentes": s.scalar(select(func.count()).select_from(Usuario).where(Usuario.activo)),
            "docentes_con_sesion": s.scalar(select(func.count(func.distinct(Sesion.usuario_id)))
                                            .where(Sesion.usuario_id.is_not(None), Sesion.expira > momento)),
            "disco": disco(datos),
            "intentos_fallidos_24h": sum(n for _, n in fallidos),
            "identidades_con_fallos": [{"identidad": i, "fallos": n} for i, n in fallidos[:LIMITE_LISTAS]],
        })
    return resultado
