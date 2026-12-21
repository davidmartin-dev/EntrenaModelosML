"""Gestión de docentes y vista global de proyectos (solo administrador)."""

from __future__ import annotations

import logging

from fastapi import APIRouter, Depends
from sqlalchemy import delete, func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from ..dependencias import admin, bd
from ..errores import ErrorApi, no_encontrado
from ..esquemas import CambioDocente, NuevoDocente, SalidaProyecto, SalidaUsuario
from ..modelos import Proyecto, Sesion, Usuario
from ..seguridad import cifrar_clave

router = APIRouter(prefix="/api/admin", tags=["administración"])
registro = logging.getLogger("entrenamodelosml.admin")


@router.get("/docentes", response_model=list[SalidaUsuario])
def listar_docentes(_: Usuario = Depends(admin), s: Session = Depends(bd)):
    return s.scalars(select(Usuario).order_by(Usuario.usuario)).all()


@router.post("/docentes", response_model=SalidaUsuario, status_code=201)
def crear_docente(datos: NuevoDocente, yo: Usuario = Depends(admin), s: Session = Depends(bd)):
    u = Usuario(usuario=datos.usuario.lower(), nombre=datos.nombre, clave_hash=cifrar_clave(datos.clave),
                rol=datos.rol)
    s.add(u)
    try:
        s.flush()
    except IntegrityError:
        raise ErrorApi(409, "usuario_existe") from None
    registro.info("%s crea el usuario %s (%s)", yo.usuario, u.usuario, u.rol)
    return u


@router.patch("/docentes/{id_}", response_model=SalidaUsuario)
def cambiar_docente(id_: int, datos: CambioDocente, yo: Usuario = Depends(admin), s: Session = Depends(bd)):
    u = s.get(Usuario, id_)
    if u is None:
        raise no_encontrado()
    quita_admin = u.rol == "admin" and (datos.rol == "docente" or datos.activo is False)
    if quita_admin:
        admins = s.scalar(select(func.count()).select_from(Usuario).where(Usuario.rol == "admin", Usuario.activo))
        if admins <= 1:
            raise ErrorApi(409, "ultimo_admin")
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
def listar_todos_los_proyectos(_: Usuario = Depends(admin), s: Session = Depends(bd)):
    return s.scalars(select(Proyecto).order_by(Proyecto.nombre)).all()
