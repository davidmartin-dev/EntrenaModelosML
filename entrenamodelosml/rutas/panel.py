"""Panel de seguimiento: resumen adaptado al rol. El administrador ve toda la instalación (o un
centro con ?centro_id=), el director su centro y el docente sus grupos."""

from __future__ import annotations

from datetime import timedelta

from fastapi import APIRouter, Depends, Request
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from ..almacen import Recursos, disco, recursos_proyecto
from .. import centros, permisos
from ..dependencias import bd, docente
from ..errores import no_encontrado
from ..informes import salida_proyecto
from ..modelos import Centro, Grupo, IntentoAcceso, Proyecto, Sesion, Usuario, ahora

router = APIRouter(prefix="/api", tags=["panel"])

DIAS_INACTIVO = 14
LIMITE_LISTAS = 8


@router.get("/panel")
def panel(request: Request, centro_id: int | None = None, yo: Usuario = Depends(docente),
          s: Session = Depends(bd)):
    datos = request.app.state.config.datos
    es_admin = permisos.es_admin(yo)
    momento = ahora()

    q_grupos = permisos.filtrar_grupos(select(Grupo), yo)
    q_proyectos = permisos.filtrar_proyectos(select(Proyecto), yo)
    centro = None
    if es_admin and centro_id is not None:
        centro = s.get(Centro, centro_id)
        if centro is None:
            raise no_encontrado()
        q_grupos = q_grupos.where(Grupo.centro_id == centro_id)
        q_proyectos = q_proyectos.where(Proyecto.centro_id == centro_id)
    elif permisos.es_director(yo):
        centro = yo.centro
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

    if centro is not None:
        # Panel de un centro (director, o administrador que lo elige): sus cuentas y su cuota.
        cuentas = select(func.count()).select_from(Usuario).where(Usuario.centro_id == centro.id,
                                                                  Usuario.rol != "admin", Usuario.activo)
        resultado.update({
            "centro": {"id": centro.id, "nombre": centro.nombre,
                       "cuota_centro_mb": centros.cuota_centro_mb(centro),
                       "ocupado": centros.ocupado(s, centro.id)},
            "docentes": s.scalar(cuentas),
            "docentes_con_sesion": s.scalar(
                select(func.count(func.distinct(Sesion.usuario_id))).join(Usuario, Usuario.id == Sesion.usuario_id)
                .where(Usuario.centro_id == centro.id, Usuario.rol != "admin", Sesion.expira > momento)),
        })
    elif es_admin:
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
