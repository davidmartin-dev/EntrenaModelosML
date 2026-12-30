"""Dependencias de FastAPI: base de datos, sesión actual y comprobación de roles."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterator

from fastapi import Depends, Request
from sqlalchemy.orm import Session

from . import auditoria
from .errores import no_autenticado, prohibido
from .modelos import Centro, Proyecto, Sesion, Usuario, ahora
from .seguridad import huella

COOKIE = "emml_sesion"


def bd(request: Request) -> Iterator[Session]:
    sesion = request.app.state.fabrica()
    try:
        yield sesion
        sesion.commit()
    except Exception:
        sesion.rollback()
        raise
    finally:
        sesion.close()


# Con scope="function" se guarda ANTES de contestar. Sin él, FastAPI (desde la 0.118) cierra la sesión después:
# quien lee nada más guardar puede ver lo anterior, y un fallo al guardar llegaría al navegador como un acierto.
BD = Depends(bd, scope="function")


def ip_cliente(request: Request) -> str:
    # Detrás de Apache/Caddy la IP real llega en X-Forwarded-For (uvicorn --proxy-headers).
    return request.client.host if request.client else ""


@dataclass
class Actual:
    usuario: Usuario | None = None
    proyecto: Proyecto | None = None


def actual(request: Request, s: Session = BD) -> Actual:
    token = request.cookies.get(COOKIE)
    if not token:
        return Actual()
    reg = s.get(Sesion, huella(token))
    if reg is None or reg.expira < ahora():
        return Actual()
    if reg.usuario_id:
        u = s.get(Usuario, reg.usuario_id)
        valido = u is not None and u.activo and (u.rol == "admin" or centro_activo(u.centro))
        if not valido:
            return Actual()
        auditoria.anotar_actor(usuario=u)
        return Actual(usuario=u)
    p = s.get(Proyecto, reg.proyecto_id) if reg.proyecto_id else None
    if p is None or p.archivado or not centro_activo(p.centro):
        return Actual()
    auditoria.anotar_actor(proyecto=p)
    return Actual(proyecto=p)


def centro_activo(c: Centro | None) -> bool:
    """Un centro desactivado no deja entrar a sus cuentas ni a su alumnado (ADR 0015)."""
    return c is not None and c.activo


def docente(a: Actual = Depends(actual)) -> Usuario:
    if a.usuario is None:
        raise no_autenticado()
    return a.usuario


def admin(u: Usuario = Depends(docente)) -> Usuario:
    if u.rol != "admin":
        raise prohibido()
    return u


def gestor(u: Usuario = Depends(docente)) -> Usuario:
    """Administrador o director (lo que se limite a su centro lo dicen las rutas con permisos.py)."""
    if u.rol not in ("admin", "director"):
        raise prohibido()
    return u


def proyecto_actual(a: Actual = Depends(actual)) -> Proyecto:
    if a.proyecto is None:
        raise no_autenticado()
    return a.proyecto
