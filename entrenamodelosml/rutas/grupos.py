"""Grupos (clases) y proyectos gestionados por los docentes.

Un docente ve y gestiona solo sus grupos y los proyectos de esos grupos; el director, los de su
centro; el administrador, todos (ver permisos.py).
"""

from __future__ import annotations

import logging

from fastapi import APIRouter, Depends, File, Form, Request, UploadFile
from pydantic import ValidationError
from sqlalchemy import delete, func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from .. import ejemplos as ej
from .. import medios
from ..operaciones import Avance
from ..almacen import borrar_carpeta_proyecto, guardar_instrucciones, leer_instrucciones
from .. import auditoria, cola, permisos
from ..dependencias import Actual, BD, docente
from ..errores import ErrorApi, no_encontrado
from ..esquemas import (MIN_CLAVE_PROYECTO, CambioGrupo, CambioProyecto, Instrucciones, NuevoGrupo, NuevoProyecto, NuevoProyectoDocente,
                        SalidaGrupo, SalidaProyecto)
from ..informes import salida_proyecto
from ..modelos import ESTADOS_EN_MARCHA, Grupo, Proyecto, Sesion, Trabajo, Usuario, ahora
from ..seguridad import cifrar_clave, normalizar_nombre, nuevo_codigo_grupo

router = APIRouter(prefix="/api", tags=["grupos y proyectos"])
registro = logging.getLogger("entrenamodelosml.docente")


def _grupo_permitido(s: Session, yo: Usuario, id_: int) -> Grupo:
    g = s.get(Grupo, id_)
    if g is None:
        raise no_encontrado()
    permisos.grupo_gestionable(yo, g)
    auditoria.anotar_grupo(g)
    return g


def _proyecto_permitido(s: Session, yo: Usuario, id_: int) -> Proyecto:
    p = s.get(Proyecto, id_)
    if p is None:
        raise no_encontrado()
    permisos.proyecto_visible(Actual(usuario=yo), p)
    auditoria.anotar_proyecto(p)
    return p


def _salida_grupo(s: Session, g: Grupo) -> SalidaGrupo:
    n = s.scalar(select(func.count()).select_from(Proyecto).where(Proyecto.grupo_id == g.id))
    return SalidaGrupo.model_validate(g).model_copy(update={"num_proyectos": n})


def _codigo_libre(s: Session) -> str:
    while True:
        c = nuevo_codigo_grupo()
        if s.scalar(select(Grupo.id).where(Grupo.codigo == c)) is None:
            return c


def crear_proyecto(s: Session, datos: NuevoProyecto, grupo: Grupo, creado_por: str) -> Proyecto:
    p = Proyecto(nombre=" ".join(datos.nombre.split()), nombre_normalizado=normalizar_nombre(datos.nombre),
                 clave_hash=cifrar_clave(datos.clave), tipo=datos.tipo, grupo=grupo, centro_id=grupo.centro_id,
                 creado_por=creado_por)
    auditoria.anotar_grupo(grupo)
    auditoria.anotar(proyecto=p.nombre)
    s.add(p)
    try:
        s.flush()
    except IntegrityError:
        raise ErrorApi(409, "proyecto_existe") from None
    auditoria.anotar_proyecto(p)
    return p


@router.get("/grupos", response_model=list[SalidaGrupo])
def listar_grupos(yo: Usuario = Depends(docente), s: Session = BD):
    q = permisos.filtrar_grupos(select(Grupo).order_by(Grupo.nombre), yo)
    return [_salida_grupo(s, g) for g in s.scalars(q)]


@router.post("/grupos", response_model=SalidaGrupo, status_code=201)
def crear_grupo(datos: NuevoGrupo, yo: Usuario = Depends(docente), s: Session = BD):
    duenyo = yo
    if datos.docente_id is not None and datos.docente_id != yo.id:
        permisos.gestiona_cuentas(yo)  # el administrador o el director crean grupos para otros
        duenyo = s.get(Usuario, datos.docente_id)
        if duenyo is None:
            raise no_encontrado()
        permisos.cuenta_visible(yo, duenyo)
    if duenyo.centro_id is None:
        raise ErrorApi(409, "cuenta_sin_centro")
    g = Grupo(nombre=datos.nombre, docente_id=duenyo.id, centro_id=duenyo.centro_id, codigo=_codigo_libre(s))
    s.add(g)
    s.flush()
    auditoria.anotar_grupo(g)
    auditoria.anotar(elemento=g.nombre)
    registro.info("%s crea el grupo %s", yo.usuario, g.nombre)
    return _salida_grupo(s, g)


@router.patch("/grupos/{id_}", response_model=SalidaGrupo)
def cambiar_grupo(id_: int, datos: CambioGrupo, yo: Usuario = Depends(docente), s: Session = BD):
    g = _grupo_permitido(s, yo, id_)
    auditoria.anotar(elemento=g.nombre, campos=sorted(datos.model_fields_set))
    if datos.nombre is not None:
        g.nombre = datos.nombre
    if datos.activo is not None:
        g.activo = datos.activo
    if datos.nuevo_codigo:
        g.codigo = _codigo_libre(s)
    return _salida_grupo(s, g)


@router.delete("/grupos/{id_}", status_code=204)
def borrar_grupo(id_: int, yo: Usuario = Depends(docente), s: Session = BD):
    g = _grupo_permitido(s, yo, id_)
    auditoria.anotar(elemento=g.nombre)
    if s.scalar(select(func.count()).select_from(Proyecto).where(Proyecto.grupo_id == g.id)):
        raise ErrorApi(409, "grupo_con_proyectos")
    s.delete(g)


@router.get("/grupos/{id_}/proyectos", response_model=list[SalidaProyecto])
def listar_proyectos_grupo(id_: int, request: Request, yo: Usuario = Depends(docente), s: Session = BD):
    g = _grupo_permitido(s, yo, id_)
    datos = request.app.state.config.datos
    return [salida_proyecto(datos, p)
            for p in s.scalars(select(Proyecto).where(Proyecto.grupo_id == g.id).order_by(Proyecto.nombre))]


@router.post("/grupos/{id_}/proyectos", response_model=SalidaProyecto, status_code=201)
def crear_proyecto_grupo(id_: int, datos: NuevoProyectoDocente, request: Request, yo: Usuario = Depends(docente),
                         s: Session = BD):
    g = _grupo_permitido(s, yo, id_)
    p = crear_proyecto(s, datos, g, "docente")
    carpeta_datos = request.app.state.config.datos
    guardar_instrucciones(carpeta_datos, p.id, datos.instrucciones)
    registro.info("%s crea el proyecto %s en el grupo %s", yo.usuario, p.nombre, g.nombre)
    return salida_proyecto(carpeta_datos, p)


@router.post("/grupos/{id_}/proyectos/importar", status_code=201)
def importar_proyecto(id_: int, request: Request, archivo: UploadFile = File(...), nombre: str = Form(...),
                      clave: str = Form(...), tipo: str = Form(""), op: str = Form(""), yo: Usuario = Depends(docente),
                      s: Session = BD):
    """Crea un proyecto nuevo en el grupo a partir de un .zip exportado o con una carpeta por clase."""
    g = _grupo_permitido(s, yo, id_)
    cfg = request.app.state.config
    limite = cfg.max_archivo_mb * 1024 * 1024 * ej.FACTOR_ZIP
    contenido = archivo.file.read(limite + 1)
    if len(contenido) > limite:
        raise ErrorApi(413, "zip_demasiado_grande")
    cabecera = ej.leer_cabecera_exportacion(contenido)
    tipo = tipo or str(cabecera.get("tipo", ""))
    try:
        datos = NuevoProyectoDocente(nombre=nombre, clave=clave, tipo=tipo,
                                     instrucciones=str(cabecera.get("instrucciones", ""))[:60_000])
    except ValidationError:
        campo = "tipo" if not tipo else ("clave" if len(clave) < MIN_CLAVE_PROYECTO else "nombre")
        raise ErrorApi(422, "datos_no_validos", campo=campo) from None
    p = crear_proyecto(s, datos, g, "docente")
    try:
        return _rellenar_importado(s, cfg, yo, g, p, cabecera, datos.instrucciones, archivo.filename or "", contenido, op)
    except Exception:
        # La base de datos se deshace sola; los archivos no, y el próximo proyecto puede tener el mismo número.
        borrar_carpeta_proyecto(cfg.datos, p.id)
        raise


def _rellenar_importado(s: Session, cfg, yo: Usuario, g: Grupo, p: Proyecto, cabecera: dict, instrucciones: str,
                        archivo: str, contenido: bytes, op: str) -> dict:
    guardar_instrucciones(cfg.datos, p.id, instrucciones)
    columnas = cabecera.get("columnas")
    if p.tipo == "numeros" and isinstance(columnas, list) and 0 < len(columnas) <= medios.MAX_COLUMNAS:
        p.columnas = [str(c)[:medios.MAX_NOMBRE_COLUMNA] or f"x{i + 1}" for i, c in enumerate(columnas)]
    for c in cabecera.get("clases", []) if isinstance(cabecera.get("clases"), list) else []:
        if isinstance(c, dict) and isinstance(c.get("nombre"), str):
            try:
                ej.obtener_o_crear_clase(s, p.id, c["nombre"])
            except ErrorApi:
                pass
    avance = Avance(cfg, op)
    try:
        resultado = ej.importar_zip(s, cfg, p, contenido, None, avance=avance)
    finally:
        avance.terminar()
    auditoria.anotar(elemento=archivo, n=resultado.anadidas)
    registro.info("%s importa el proyecto %s en el grupo %s (%d ejemplos)", yo.usuario, p.nombre, g.nombre,
                  resultado.anadidas)
    return {"proyecto": salida_proyecto(cfg.datos, p), **resultado.como_dict()}


@router.patch("/proyectos/{id_}", response_model=SalidaProyecto)
def cambiar_proyecto(id_: int, datos: CambioProyecto, request: Request, yo: Usuario = Depends(docente),
                     s: Session = BD):
    p = _proyecto_permitido(s, yo, id_)
    auditoria.anotar(campos=sorted(datos.model_fields_set))
    if datos.archivado is not None and datos.archivado != p.archivado:
        auditoria.anotar(tipo="proyecto_archivado" if datos.archivado else "proyecto_restaurado")
    if datos.nombre is not None:
        p.nombre = " ".join(datos.nombre.split())
        p.nombre_normalizado = normalizar_nombre(datos.nombre)
    if datos.clave is not None:
        p.clave_hash = cifrar_clave(datos.clave)
    if datos.archivado is not None:
        if datos.archivado != p.archivado:
            p.archivado_el = ahora() if datos.archivado else None
        p.archivado = datos.archivado
    if datos.grupo_id is not None:
        g = _grupo_permitido(s, yo, datos.grupo_id)
        if g.centro_id != p.centro_id:  # solo el administrador llega aquí con otro centro
            raise ErrorApi(409, "otro_centro")
        p.grupo = g
    if datos.cuota_mb is not None:
        p.cuota_mb = datos.cuota_mb or None  # 0 vuelve a la cuota general
    if datos.clave is not None or datos.archivado:
        s.execute(delete(Sesion).where(Sesion.proyecto_id == p.id))
    try:
        s.flush()
    except IntegrityError:
        raise ErrorApi(409, "proyecto_existe") from None
    return salida_proyecto(request.app.state.config.datos, p)


@router.get("/proyectos/{id_}/instrucciones", response_model=Instrucciones)
def ver_instrucciones(id_: int, request: Request, yo: Usuario = Depends(docente), s: Session = BD):
    p = _proyecto_permitido(s, yo, id_)
    return Instrucciones(texto=leer_instrucciones(request.app.state.config.datos, p.id))


@router.put("/proyectos/{id_}/instrucciones", response_model=Instrucciones)
def editar_instrucciones(id_: int, datos: Instrucciones, request: Request, yo: Usuario = Depends(docente),
                         s: Session = BD):
    p = _proyecto_permitido(s, yo, id_)
    auditoria.anotar(campos=["instrucciones"])
    guardar_instrucciones(request.app.state.config.datos, p.id, datos.texto)
    registro.info("%s edita las instrucciones del proyecto %s", yo.usuario, p.nombre)
    return datos


@router.delete("/proyectos/{id_}", status_code=204)
def borrar_proyecto(id_: int, request: Request, yo: Usuario = Depends(docente), s: Session = BD):
    """Borrado definitivo. Por seguridad, el proyecto debe estar archivado antes."""
    p = _proyecto_permitido(s, yo, id_)
    if not p.archivado:
        raise ErrorApi(409, "archivar_antes_de_borrar")
    cfg = request.app.state.config
    if s.scalar(select(Trabajo.id).where(Trabajo.proyecto_id == p.id, Trabajo.estado.in_(ESTADOS_EN_MARCHA)).limit(1)):
        raise ErrorApi(409, "proyecto_entrenando")
    cola.olvidar_proyecto(s, cfg, p.id)
    s.execute(delete(Sesion).where(Sesion.proyecto_id == p.id))
    registro.info("%s borra definitivamente el proyecto %s", yo.usuario, p.nombre)
    id_proyecto = p.id
    s.delete(p)
    s.flush()
    borrar_carpeta_proyecto(cfg.datos, id_proyecto)
