"""Permisos por rol y por centro (ADR 0015). Las rutas no comparan roles por su cuenta: usan esto.

- Administrador: toda la instalación.
- Director: todo lo de su centro (cuentas de docentes, grupos, proyectos, ajustes del centro).
- Docente: sus grupos y los proyectos de sus grupos.
- Alumnado: el proyecto en el que ha entrado.

Lo que es de otro centro responde 404, como si no existiera; lo que es del mismo centro pero no
le toca, 403.
"""

from __future__ import annotations

from sqlalchemy import Select, select

from .dependencias import Actual
from .errores import ErrorApi, no_autenticado, no_encontrado, prohibido
from .modelos import Grupo, Proyecto, Usuario


def es_admin(u: Usuario | None) -> bool:
    return u is not None and u.rol == "admin"


def es_director(u: Usuario | None) -> bool:
    return u is not None and u.rol == "director"


def centro_de(a: Actual) -> int | None:
    if a.usuario is not None:
        return a.usuario.centro_id
    if a.proyecto is not None:
        return a.proyecto.centro_id
    return None


def _mismo_centro(u: Usuario, centro_id: int | None) -> None:
    if not es_admin(u) and u.centro_id != centro_id:
        raise no_encontrado()


# --- Centros --------------------------------------------------------------------------------

def centro_gestionable(u: Usuario, centro_id: int) -> None:
    """Administrador, o director de ese centro."""
    _mismo_centro(u, centro_id)
    if not (es_admin(u) or es_director(u)):
        raise prohibido()


def centro_filtro(u: Usuario, pedido: int | None = None) -> int | None:
    """Centro al que se limita un listado: el del director, o el que pida el administrador (None = todos)."""
    if es_admin(u):
        return pedido
    return u.centro_id


# --- Cuentas --------------------------------------------------------------------------------

def gestiona_cuentas(u: Usuario) -> None:
    if not (es_admin(u) or es_director(u)):
        raise prohibido()


def cuenta_gestionable(u: Usuario, otra: Usuario) -> None:
    """El administrador gestiona cualquier cuenta; el director, los docentes de su centro."""
    if es_admin(u):
        return
    _mismo_centro(u, otra.centro_id)
    gestiona_cuentas(u)
    if otra.rol != "docente":
        raise prohibido()


def cuenta_visible(u: Usuario, otra: Usuario) -> None:
    """Ver los proyectos de una cuenta: el administrador cualquiera; el director, las de su centro."""
    if es_admin(u):
        return
    _mismo_centro(u, otra.centro_id)
    gestiona_cuentas(u)
    if otra.rol == "admin":
        raise prohibido()


# --- Grupos y proyectos ---------------------------------------------------------------------

def grupo_gestionable(u: Usuario, g: Grupo) -> None:
    if es_admin(u):
        return
    _mismo_centro(u, g.centro_id)
    if not (es_director(u) or g.docente_id == u.id):
        raise prohibido()


def proyecto_visible(a: Actual, p: Proyecto) -> None:
    """Lanza el error que toque si quien pide no puede ver el proyecto."""
    if a.proyecto is not None:
        if a.proyecto.id == p.id:
            return
        if a.proyecto.centro_id != p.centro_id:
            raise no_encontrado()
        raise prohibido()
    u = a.usuario
    if u is None:
        raise no_autenticado()
    if es_admin(u):
        return
    _mismo_centro(u, p.centro_id)
    if not (es_director(u) or (p.grupo is not None and p.grupo.docente_id == u.id)):
        raise prohibido()


def puede_ver(a: Actual, p: Proyecto) -> bool:
    try:
        proyecto_visible(a, p)
    except ErrorApi:
        return False
    return True


def filtrar_grupos(q: Select, u: Usuario) -> Select:
    """Grupos que ve: todos (admin), los del centro (director) o los suyos (docente)."""
    if es_admin(u):
        return q
    if es_director(u):
        return q.where(Grupo.centro_id == u.centro_id)
    return q.where(Grupo.docente_id == u.id)


def filtrar_proyectos(q: Select, u: Usuario) -> Select:
    if es_admin(u):
        return q
    if es_director(u):
        return q.where(Proyecto.centro_id == u.centro_id)
    return q.where(Proyecto.grupo_id.in_(select(Grupo.id).where(Grupo.docente_id == u.id)))
