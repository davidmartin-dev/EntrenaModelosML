"""Alta de proyectos por el alumnado y datos del proyecto abierto."""

from __future__ import annotations

import logging

from fastapi import APIRouter, Depends, Request, Response
from sqlalchemy import select
from sqlalchemy.orm import Session

from .. import auditoria
from ..almacen import leer_instrucciones
from ..dependencias import bd, centro_activo, ip_cliente, proyecto_actual
from ..errores import ErrorApi
from ..esquemas import AltaAlumnado, Instrucciones, SalidaProyecto
from ..informes import salida_proyecto
from ..modelos import Grupo, Proyecto, ahora
from ..seguridad import bloqueado, registrar_intento
from .grupos import crear_proyecto
from .sesion import _abrir_sesion

router = APIRouter(prefix="/api", tags=["alumnado"])
registro = logging.getLogger("entrenamodelosml.alumnado")


@router.post("/proyectos/alta", status_code=201)
def alta_proyecto(datos: AltaAlumnado, request: Request, respuesta: Response, s: Session = Depends(bd)):
    cfg = request.app.state.config
    if not cfg.alta_alumnado:
        raise ErrorApi(403, "alta_desactivada")
    codigo = datos.codigo_grupo.strip().upper()
    auditoria.anotar(perfil="alumnado", usuario=" ".join(datos.nombre.split()))
    identidad = f"grupo:{codigo}"
    if bloqueado(s, identidad, ip_cliente(request), cfg.intentos_max * 4, cfg.ventana_intentos_minutos):
        raise ErrorApi(429, "demasiados_intentos", minutos=cfg.ventana_intentos_minutos)
    g = s.scalar(select(Grupo).where(Grupo.codigo == codigo, Grupo.activo.is_(True)))
    registrar_intento(s, identidad, ip_cliente(request), g is not None)
    if g is None:
        s.commit()
        raise ErrorApi(404, "codigo_grupo_incorrecto")
    if not centro_activo(g.centro):
        s.commit()
        raise ErrorApi(403, "centro_deshabilitado")
    p = crear_proyecto(s, datos, g, "alumnado")
    auditoria.anotar_actor(proyecto=p)
    p.ultimo_acceso = ahora()
    _abrir_sesion(request, respuesta, s, proyecto_id=p.id)
    registro.info("Alta de proyecto %s en el grupo %s desde %s", p.nombre, g.nombre, ip_cliente(request))
    return {"tipo": "proyecto", "proyecto": salida_proyecto(cfg.datos, p)}


@router.get("/proyecto", response_model=SalidaProyecto)
def proyecto_abierto(request: Request, p: Proyecto = Depends(proyecto_actual)):
    return salida_proyecto(request.app.state.config.datos, p)


@router.get("/proyecto/instrucciones", response_model=Instrucciones)
def instrucciones_proyecto_abierto(request: Request, p: Proyecto = Depends(proyecto_actual)):
    return Instrucciones(texto=leer_instrucciones(request.app.state.config.datos, p.id))
