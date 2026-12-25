"""Gestión de cuentas y vista de proyectos: el administrador, de toda la instalación; el director,
de su centro (ver permisos.py y ADR 0015)."""

from __future__ import annotations

import logging

from fastapi import APIRouter, Depends, Request
from sqlalchemy import delete, func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from .. import auditoria, permisos
from ..almacen import Recursos, recursos_proyecto
from ..dependencias import bd, docente, gestor
from ..errores import ErrorApi, no_encontrado, prohibido
from ..esquemas import CambioDocente, NuevoDocente, SalidaDocente, SalidaProyecto, SalidaRecursos, SalidaUsuario
from ..informes import salida_proyecto
from ..modelos import Centro, Grupo, Proyecto, Sesion, Usuario
from ..seguridad import cifrar_clave

router = APIRouter(prefix="/api/admin", tags=["administración"])
registro = logging.getLogger("entrenamodelosml.admin")


@router.get("/docentes", response_model=list[SalidaDocente])
def listar_docentes(request: Request, centro_id: int | None = None, yo: Usuario = Depends(gestor),
                    s: Session = Depends(bd)):
    """Cuentas con el número de grupos y proyectos y el total de recursos de sus proyectos.
    El director ve las de su centro (sin los administradores); el administrador, todas o las de
    `?centro_id=`."""
    datos = request.app.state.config.datos
    q = select(Usuario).order_by(Usuario.usuario)
    filtro = permisos.centro_filtro(yo, centro_id)
    if filtro is not None:
        q = q.where(Usuario.centro_id == filtro)
    if not permisos.es_admin(yo) or centro_id is not None:
        q = q.where(Usuario.rol != "admin")
    salida = []
    for u in s.scalars(q):
        ids = s.scalars(select(Proyecto.id).join(Grupo).where(Grupo.docente_id == u.id)).all()
        total = Recursos()
        for i in ids:
            total = total + recursos_proyecto(datos, i)
        num_grupos = s.scalar(select(func.count()).select_from(Grupo).where(Grupo.docente_id == u.id))
        salida.append(SalidaDocente.model_validate(u).model_copy(update={
            "centro_nombre": u.centro.nombre if u.centro else None,
            "num_grupos": num_grupos, "num_proyectos": len(ids), "recursos": SalidaRecursos(**total.como_dict())}))
    return salida


def _cuenta(s: Session, id_: int) -> Usuario:
    u = s.get(Usuario, id_)
    if u is None:
        raise no_encontrado()
    return u


@router.get("/docentes/{id_}/proyectos", response_model=list[SalidaProyecto])
def proyectos_de_docente(id_: int, request: Request, yo: Usuario = Depends(docente), s: Session = Depends(bd)):
    permisos.cuenta_visible(yo, _cuenta(s, id_))
    datos = request.app.state.config.datos
    q = select(Proyecto).join(Grupo).where(Grupo.docente_id == id_).order_by(Grupo.nombre, Proyecto.nombre)
    return [salida_proyecto(datos, p) for p in s.scalars(q)]


def _centro_existente(s: Session, centro_id: int) -> Centro:
    c = s.get(Centro, centro_id)
    if c is None:
        raise no_encontrado()
    return c


@router.post("/docentes", response_model=SalidaUsuario, status_code=201)
def crear_docente(datos: NuevoDocente, yo: Usuario = Depends(gestor), s: Session = Depends(bd)):
    if permisos.es_admin(yo):
        centro_id = _centro_existente(s, datos.centro_id).id if datos.centro_id is not None else yo.centro_id
    else:
        # El director solo crea docentes, y siempre en su centro.
        if datos.rol != "docente":
            raise prohibido()
        centro_id = yo.centro_id
    auditoria.anotar_centro(s.get(Centro, centro_id) if datos.rol != "admin" else None)
    auditoria.anotar(elemento=datos.usuario.lower())
    u = Usuario(usuario=datos.usuario.lower(), nombre=datos.nombre, clave_hash=cifrar_clave(datos.clave),
                rol=datos.rol, centro_id=centro_id)
    s.add(u)
    try:
        s.flush()
    except IntegrityError:
        raise ErrorApi(409, "usuario_existe") from None
    registro.info("%s crea el usuario %s (%s, centro %s)", yo.usuario, u.usuario, u.rol, centro_id)
    return u


@router.patch("/docentes/{id_}", response_model=SalidaUsuario)
def cambiar_docente(id_: int, datos: CambioDocente, yo: Usuario = Depends(docente), s: Session = Depends(bd)):
    u = _cuenta(s, id_)
    permisos.cuenta_gestionable(yo, u)
    auditoria.anotar_cuenta(u)
    auditoria.anotar(campos=sorted(datos.model_fields_set))
    if not permisos.es_admin(yo) and ((datos.rol is not None and datos.rol != u.rol) or datos.centro_id is not None):
        raise prohibido()  # nombrar directores o cambiar de centro es cosa del administrador
    quita_admin = u.rol == "admin" and ((datos.rol is not None and datos.rol != "admin") or datos.activo is False)
    if quita_admin:
        admins = s.scalar(select(func.count()).select_from(Usuario).where(Usuario.rol == "admin", Usuario.activo))
        if admins <= 1:
            raise ErrorApi(409, "ultimo_admin")
    if datos.centro_id is not None and datos.centro_id != u.centro_id:
        _centro_existente(s, datos.centro_id)
        if s.scalar(select(func.count()).select_from(Grupo).where(Grupo.docente_id == u.id)):
            raise ErrorApi(409, "cuenta_con_grupos")
        u.centro_id = datos.centro_id
    if datos.nombre is not None:
        u.nombre = datos.nombre
    if datos.rol is not None:
        u.rol = datos.rol
    if datos.activo is not None:
        u.activo = datos.activo
    if datos.clave is not None:
        u.clave_hash = cifrar_clave(datos.clave)
    if datos.clave is not None or datos.activo is False:
        s.execute(delete(Sesion).where(Sesion.usuario_id == u.id))
    registro.info("%s modifica el usuario %s", yo.usuario, u.usuario)
    return u


@router.get("/proyectos", response_model=list[SalidaProyecto])
def listar_todos_los_proyectos(request: Request, centro_id: int | None = None, yo: Usuario = Depends(gestor),
                               s: Session = Depends(bd)):
    datos = request.app.state.config.datos
    q = select(Proyecto).order_by(Proyecto.nombre)
    filtro = permisos.centro_filtro(yo, centro_id)
    if filtro is not None:
        q = q.where(Proyecto.centro_id == filtro)
    return [salida_proyecto(datos, p) for p in s.scalars(q)]
