"""Centros (ADR 0015). El administrador los crea, cambia y borra y fija sus cuotas; el director de
cada centro ve el suyo, fija su caducidad, habilita o deshabilita en él los módulos y exportadores
de la instalación y hace copias del centro."""

from __future__ import annotations

import logging

from fastapi import APIRouter, Depends, Request
from fastapi.responses import FileResponse
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from .. import auditoria, caducidad, centros, copias, exportadores, permisos
from ..dependencias import admin, bd, docente, gestor
from ..errores import ErrorApi, no_encontrado, prohibido
from ..esquemas import AjustesCentro, CambioCentro, Habilitar, NuevoCentro
from ..modelos import Centro, Grupo, Modulo, Proyecto, Usuario, ahora
from ..modulos import ErrorManifiesto, info_modulo, sincronizar, texto
from .administracion import _hay_tarea, lanzar_tarea, resumen_proyecto
from .entrenamiento import _idioma

router = APIRouter(prefix="/api/centros", tags=["centros"])
registro = logging.getLogger("entrenamodelosml.centros")

COPIAS_CONSERVAR = 5


def _cfg(request: Request):
    return request.app.state.config


def _centro(s: Session, yo: Usuario, cid: int) -> Centro:
    c = s.get(Centro, cid)
    if c is None:
        raise no_encontrado()
    permisos.centro_gestionable(yo, cid)
    auditoria.anotar_centro(c)
    return c


def _salida(s: Session, cfg, c: Centro) -> dict:
    archivar, borrar = centros.caducidad(cfg, c)
    return {
        "id": c.id, "nombre": c.nombre, "activo": c.activo, "creado": c.creado,
        "ajustes": centros.ajustes(c),
        # Valores que rigen ahora (los del centro o, si no los fija, los de la instalación).
        "efectivos": {"cuota_centro_mb": centros.cuota_centro_mb(c),
                      "cuota_proyecto_mb": int(centros.ajustes(c).get("cuota_proyecto_mb") or cfg.cuota_proyecto_mb),
                      "caducidad_archivar_dias": archivar, "caducidad_borrar_dias": borrar},
        "instalacion": {"cuota_proyecto_mb": cfg.cuota_proyecto_mb,
                        "caducidad_archivar_dias": cfg.caducidad_archivar_dias,
                        "caducidad_borrar_dias": cfg.caducidad_borrar_dias},
        "uso": {"bytes": centros.ocupado(s, c.id)},
        "docentes": s.scalar(select(func.count()).select_from(Usuario)
                             .where(Usuario.centro_id == c.id, Usuario.rol != "admin")),
        "directores": s.scalar(select(func.count()).select_from(Usuario)
                               .where(Usuario.centro_id == c.id, Usuario.rol == "director")),
        "grupos": s.scalar(select(func.count()).select_from(Grupo).where(Grupo.centro_id == c.id)),
        "proyectos": s.scalar(select(func.count()).select_from(Proyecto).where(Proyecto.centro_id == c.id)),
    }


# --- Centros ----------------------------------------------------------------------------------

@router.get("")
def listar(request: Request, yo: Usuario = Depends(gestor), s: Session = Depends(bd)):
    """Todos los centros (administrador) o el propio (director)."""
    q = select(Centro).order_by(Centro.nombre)
    if not permisos.es_admin(yo):
        q = q.where(Centro.id == yo.centro_id)
    return [_salida(s, _cfg(request), c) for c in s.scalars(q)]


@router.post("", status_code=201)
def crear(datos: NuevoCentro, request: Request, yo: Usuario = Depends(admin), s: Session = Depends(bd)):
    c = Centro(nombre=datos.nombre.strip(), ajustes={})
    s.add(c)
    s.flush()
    auditoria.anotar_centro(c)
    auditoria.anotar(elemento=c.nombre)
    registro.info("%s crea el centro %s", yo.usuario, c.nombre)
    return _salida(s, _cfg(request), c)


@router.get("/{cid}")
def ver(cid: int, request: Request, yo: Usuario = Depends(docente), s: Session = Depends(bd)):
    return _salida(s, _cfg(request), _centro(s, yo, cid))


@router.patch("/{cid}")
def cambiar(cid: int, datos: CambioCentro, request: Request, yo: Usuario = Depends(docente),
            s: Session = Depends(bd)):
    c = _centro(s, yo, cid)
    if not permisos.es_admin(yo):
        raise prohibido()
    auditoria.anotar(elemento=c.nombre, campos=sorted(datos.model_fields_set))
    if datos.nombre is not None:
        c.nombre = datos.nombre.strip()
    if datos.activo is not None:
        if not datos.activo and yo.centro_id == c.id:
            raise ErrorApi(409, "centro_propio")  # el administrador no se deja fuera a sí mismo
        c.activo = datos.activo
    registro.info("%s modifica el centro %s", yo.usuario, c.nombre)
    return _salida(s, _cfg(request), c)


@router.delete("/{cid}", status_code=204)
def borrar(cid: int, yo: Usuario = Depends(docente), s: Session = Depends(bd)):
    """Solo un centro vacío (sin cuentas, grupos ni proyectos)."""
    c = _centro(s, yo, cid)
    if not permisos.es_admin(yo):
        raise prohibido()
    auditoria.anotar(elemento=c.nombre)
    for modelo in (Usuario, Grupo, Proyecto):
        if s.scalar(select(func.count()).select_from(modelo).where(modelo.centro_id == c.id)):
            raise ErrorApi(409, "centro_no_vacio")
    registro.info("%s borra el centro %s", yo.usuario, c.nombre)
    s.delete(c)


@router.patch("/{cid}/ajustes")
def cambiar_ajustes(cid: int, datos: AjustesCentro, request: Request, yo: Usuario = Depends(docente),
                    s: Session = Depends(bd)):
    """Cuotas (solo el administrador) y caducidad (también el director). null = la de la instalación."""
    c = _centro(s, yo, cid)
    cambios = datos.model_dump(exclude_unset=True)
    auditoria.anotar(elemento=c.nombre, campos=sorted(cambios))
    if not permisos.es_admin(yo) and any(k in centros.CLAVES_ADMIN for k in cambios):
        raise prohibido()
    centros.cambiar(c, cambios)
    registro.info("%s cambia los ajustes del centro %s: %s", yo.usuario, c.nombre, cambios)
    return _salida(s, _cfg(request), c)


# --- Módulos y exportadores del centro ---------------------------------------------------------

def _modulos(s: Session, request: Request, c: Centro) -> dict:
    cfg, idioma = _cfg(request), _idioma(request)
    fuera = centros.modulos_deshabilitados(c)
    modulos = []
    for fila in s.scalars(select(Modulo).order_by(Modulo.integrado.desc(), Modulo.id)):
        try:
            _, m = info_modulo(s, fila.id)
        except KeyError:
            continue
        modulos.append({"id": fila.id, "nombre": texto(m, "nombre", idioma, fila.id), "tipos": m["tipos"],
                        "experimental": bool(m.get("experimental")), "habilitado_instalacion": fila.habilitado,
                        "habilitado": fila.habilitado and fila.id not in fuera})
    fuera_exp = set(centros.ajustes(c).get("exportadores_deshabilitados") or [])
    lista_exp = []
    for id_, carpeta in exportadores.carpetas(cfg.datos).items():
        try:
            m = exportadores.leer_manifiesto(carpeta)
        except ErrorManifiesto:
            continue
        en_instalacion = id_ not in cfg.exportadores_deshabilitados
        lista_exp.append({"id": id_, "nombre": exportadores.texto(m, "nombre", idioma, id_),
                          "destinos": m["destinos"], "experimental": bool(m.get("experimental")),
                          "habilitado_instalacion": en_instalacion,
                          "habilitado": en_instalacion and id_ not in fuera_exp})
    lista_exp.sort(key=lambda d: d["id"])
    return {"modulos": modulos, "exportadores": lista_exp}


@router.get("/{cid}/modulos")
def ver_modulos(cid: int, request: Request, yo: Usuario = Depends(docente), s: Session = Depends(bd)):
    c = _centro(s, yo, cid)
    sincronizar(s, _cfg(request).datos)
    return _modulos(s, request, c)


@router.patch("/{cid}/modulos/{id_}")
def cambiar_modulo(cid: int, id_: str, datos: Habilitar, request: Request, yo: Usuario = Depends(docente),
                   s: Session = Depends(bd)):
    c = _centro(s, yo, cid)
    fila = s.get(Modulo, id_)
    if fila is None:
        raise no_encontrado()
    auditoria.anotar(modulo=id_, tipo="modulo_habilitado" if datos.habilitado else "modulo_deshabilitado")
    if datos.habilitado and not fila.habilitado:
        raise ErrorApi(409, "modulo_deshabilitado_instalacion")
    centros.cambiar_lista(c, "modulos_deshabilitados", id_, not datos.habilitado)
    registro.info("%s %s el módulo %s en el centro %s", yo.usuario,
                  "habilita" if datos.habilitado else "deshabilita", id_, c.nombre)
    return next(m for m in _modulos(s, request, c)["modulos"] if m["id"] == id_)


@router.patch("/{cid}/exportadores/{id_}")
def cambiar_exportador(cid: int, id_: str, datos: Habilitar, request: Request, yo: Usuario = Depends(docente),
                       s: Session = Depends(bd)):
    c = _centro(s, yo, cid)
    cfg = _cfg(request)
    if id_ not in exportadores.carpetas(cfg.datos):
        raise no_encontrado()
    auditoria.anotar(modulo=id_, tipo="modulo_habilitado" if datos.habilitado else "modulo_deshabilitado")
    if datos.habilitado and id_ in cfg.exportadores_deshabilitados:
        raise ErrorApi(409, "modulo_deshabilitado_instalacion")
    centros.cambiar_lista(c, "exportadores_deshabilitados", id_, not datos.habilitado)
    registro.info("%s %s el exportador %s en el centro %s", yo.usuario,
                  "habilita" if datos.habilitado else "deshabilita", id_, c.nombre)
    return next((e for e in _modulos(s, request, c)["exportadores"] if e["id"] == id_), {"id": id_})


# --- Caducidad del centro -----------------------------------------------------------------------

@router.get("/{cid}/caducidad")
def ver_caducidad(cid: int, request: Request, yo: Usuario = Depends(docente), s: Session = Depends(bd)):
    """Proyectos del centro que se archivarían o borrarían con sus ajustes actuales."""
    c = _centro(s, yo, cid)
    r = caducidad.revisar(_cfg(request), s, centro_id=c.id)
    return {"archivar": [resumen_proyecto(p) for p in r["archivar"]],
            "borrar": [resumen_proyecto(p) for p in r["borrar"]]}


# --- Copias del centro --------------------------------------------------------------------------

def _tipo_copia(cid: int) -> str:
    return f"copia_centro_{cid}"


@router.get("/{cid}/copias")
def listar_copias(cid: int, request: Request, yo: Usuario = Depends(docente), s: Session = Depends(bd)):
    c = _centro(s, yo, cid)
    return {"copias": copias.listar(_cfg(request), c.id), "en_curso": _hay_tarea(_tipo_copia(c.id)),
            "conservar": COPIAS_CONSERVAR}


@router.post("/{cid}/copias", status_code=202)
def crear_copia(cid: int, request: Request, yo: Usuario = Depends(docente), s: Session = Depends(bd)):
    c = _centro(s, yo, cid)
    cfg, motor, centro_id = _cfg(request), request.app.state.motor, c.id
    nombre = f"{copias.PREFIJO}centro{centro_id}-{ahora().strftime('%Y%m%d-%H%M%S')}.zip"
    auditoria.anotar(elemento=nombre)

    def hacer(avance):
        ruta = copias.crear(cfg, motor, avance=avance, nombre=nombre, centro_id=centro_id)
        copias.podar(cfg, COPIAS_CONSERVAR, centro_id)
        return {"nombre": ruta.name, "tamano": ruta.stat().st_size}

    registro.info("%s crea una copia del centro %s", yo.usuario, c.nombre)
    return {"tarea": lanzar_tarea(_tipo_copia(centro_id), hacer, yo.usuario, centro_id, cfg=cfg)}


@router.get("/{cid}/copias/{nombre}")
def descargar_copia(cid: int, nombre: str, request: Request, yo: Usuario = Depends(docente),
                    s: Session = Depends(bd)):
    c = _centro(s, yo, cid)
    ruta = copias.ruta_valida(_cfg(request), nombre, c.id)
    if ruta is None:
        raise no_encontrado()
    auditoria.anotar(elemento=nombre)
    registro.info("%s descarga la copia %s del centro %s", yo.usuario, nombre, c.nombre)
    return FileResponse(ruta, media_type="application/zip", filename=nombre)


@router.delete("/{cid}/copias/{nombre}", status_code=204)
def borrar_copia(cid: int, nombre: str, request: Request, yo: Usuario = Depends(docente),
                 s: Session = Depends(bd)):
    c = _centro(s, yo, cid)
    ruta = copias.ruta_valida(_cfg(request), nombre, c.id)
    if ruta is None:
        raise no_encontrado()
    auditoria.anotar(elemento=nombre)
    ruta.unlink()
    registro.info("%s borra la copia %s del centro %s", yo.usuario, nombre, c.nombre)
