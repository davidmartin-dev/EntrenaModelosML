"""Consulta de la auditoría (ADR 0018): el administrador, toda la instalación; el director, solo los
sucesos de su centro."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Literal

from fastapi import APIRouter, Depends, Query, Request
from sqlalchemy import select
from sqlalchemy.orm import Session

from .. import auditoria, exportadores, permisos
from ..dependencias import bd, gestor
from ..errores import ErrorApi, no_encontrado
from ..modelos import Centro, Grupo, Modulo, Proyecto, Usuario
from ..modulos import ErrorManifiesto
from .entrenamiento import _idioma, _nombres_modulos

router = APIRouter(prefix="/api/auditoria", tags=["auditoría"])


def _modulos(request: Request, s: Session) -> dict[str, str]:
    """Nombre de cada algoritmo y exportador instalado, por su identificador."""
    idioma = _idioma(request)
    nombres = {id_: d["nombre"] for id_, d in _nombres_modulos(s, idioma).items()}
    for id_, carpeta in exportadores.carpetas(request.app.state.config.datos).items():
        try:
            nombres[id_] = exportadores.texto(exportadores.leer_manifiesto(carpeta), "nombre", idioma, id_)
        except ErrorManifiesto:
            nombres[id_] = id_
    return nombres


def _utc(momento: datetime | None) -> datetime | None:
    if momento is None or momento.tzinfo is None:
        return momento
    try:
        return momento.astimezone(timezone.utc).replace(tzinfo=None)
    except OverflowError:
        raise ErrorApi(422, "datos_no_validos", campo="fecha") from None


@router.get("")
def consultar(request: Request, perfil: Literal["", *auditoria.PERFILES] = "",
              usuario: str = Query("", max_length=120), centro_id: int | None = Query(None, ge=0),
              grupo: str = Query("", max_length=120), modulo: str = Query("", max_length=120),
              tipo: Literal["", *auditoria.CATEGORIAS, *auditoria.TIPOS] = "",
              desde: datetime | None = None, hasta: datetime | None = None, limite: int = 50,
              yo: Usuario = Depends(gestor), s: Session = Depends(bd)):
    """Los sucesos más recientes que cumplen los filtros. `tipo` admite un suceso o una categoría;
    `centro_id=0`, los que no son de ningún centro (el director siempre recibe los de su centro);
    `hasta` no se incluye; `limite` es 10, 20, 50, 100, 200, 500 o 1000."""
    if limite not in auditoria.LIMITES:
        raise ErrorApi(422, "datos_no_validos", campo="limite")
    if not permisos.es_admin(yo) and yo.centro_id is None:
        raise no_encontrado()
    centro_id = permisos.centro_filtro(yo, centro_id)
    centro_desde = None
    if centro_id:
        c = s.get(Centro, centro_id)
        if c is None:
            raise no_encontrado()
        # MySQL redondea al segundo la fecha de alta: se deja un margen.
        centro_desde = c.creado - timedelta(seconds=1)
    nombres = _modulos(request, s)
    pedido = auditoria.normalizar(modulo)
    registros, hay_mas = auditoria.buscar(
        request.app.state.config.carpeta_registros, limite, perfil=perfil, usuario=usuario, centro_id=centro_id,
        centro_desde=centro_desde, grupo=grupo, modulo=modulo,
        modulos={id_ for id_, n in nombres.items() if pedido and pedido in auditoria.normalizar(n)},
        tipo=tipo, desde=_utc(desde), hasta=_utc(hasta))
    for r in registros:
        if r.get("modulo"):
            r["modulo_nombre"] = ", ".join(nombres.get(x, x) for x in r["modulo"].split(", "))
    return {"registros": registros, "limite": limite, "hay_mas": hay_mas}


@router.get("/opciones")
def opciones(request: Request, centro_id: int | None = None, yo: Usuario = Depends(gestor), s: Session = Depends(bd)):
    """Valores para los filtros: tipos de suceso por categoría y los usuarios, grupos y módulos actuales."""
    centro_id = permisos.centro_filtro(yo, centro_id)
    usuarios, proyectos, grupos = select(Usuario.usuario), select(Proyecto.nombre), select(Grupo.nombre)
    if centro_id is not None:
        usuarios = usuarios.where(Usuario.centro_id == centro_id, Usuario.rol != "admin")
        proyectos = proyectos.where(Proyecto.centro_id == centro_id)
        grupos = grupos.where(Grupo.centro_id == centro_id)
    return {"categorias": auditoria.CATEGORIAS, "perfiles": auditoria.PERFILES, "limites": auditoria.LIMITES,
            "usuarios": sorted(set(s.scalars(usuarios)) | set(s.scalars(proyectos))),
            "grupos": sorted(set(s.scalars(grupos))),
            "modulos": sorted(set(_modulos(request, s).values()))}
