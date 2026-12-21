"""Dependencias de FastAPI: base de datos, sesión actual y comprobación de roles."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterator

from fastapi import Depends, Request
from sqlalchemy.orm import Session

from .errores import no_autenticado, prohibido
from .modelos import Proyecto, Sesion, Usuario, ahora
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


def ip_cliente(request: Request) -> str:
    # Detrás de Apache/Caddy la IP real llega en X-Forwarded-For (uvicorn --proxy-headers).
    return request.client.host if request.client else ""


@dataclass
class Actual:
    usuario: Usuario | None = None
    proyecto: Proyecto | None = None


def actual(request: Request, s: Session = Depends(bd)) -> Actual:
    token = request.cookies.get(COOKIE)
    if not token:
        return Actual()
    reg = s.get(Sesion, huella(token))
    if reg is None or reg.expira < ahora():
        return Actual()
    if reg.usuario_id:
        u = s.get(Usuario, reg.usuario_id)
        return Actual(usuario=u if u and u.activo else None)
    p = s.get(Proyecto, reg.proyecto_id) if reg.proyecto_id else None
    return Actual(proyecto=p if p and not p.archivado else None)


def docente(a: Actual = Depends(actual)) -> Usuario:
    if a.usuario is None:
        raise no_autenticado()
    return a.usuario


def admin(u: Usuario = Depends(docente)) -> Usuario:
    if u.rol != "admin":
        raise prohibido()
    return u


def proyecto_actual(a: Actual = Depends(actual)) -> Proyecto:
    if a.proyecto is None:
        raise no_autenticado()
    return a.proyecto
