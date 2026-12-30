"""Estado del servidor, instalación inicial e inicio/cierre de sesión."""

from __future__ import annotations

import logging
from datetime import timedelta
from functools import lru_cache
from pathlib import Path

from fastapi import APIRouter, Depends, Request, Response
from sqlalchemy import delete, func, select
from sqlalchemy.orm import Session

from .. import __version__, auditoria, paquetes, versiones
from ..ejemplos import FACTOR_ZIP
from ..textos import idiomas_interfaz
from ..dependencias import COOKIE, Actual, actual, BD, centro_activo, docente, ip_cliente
from ..errores import ErrorApi
from ..esquemas import CambioClavePropia, CambioPerfil, EntradaProyecto, EntradaUsuario, NuevoAdmin, SalidaUsuario
from ..informes import salida_proyecto
from ..modelos import NOMBRE_CENTRO_POR_DEFECTO, Centro, Proyecto, Sesion, Usuario, ahora
from ..seguridad import (bloqueado, cifrar_clave, comprobar_clave, huella, normalizar_nombre, nuevo_token,
                         registrar_intento)

router = APIRouter(prefix="/api", tags=["sesión"])

LOCALES = Path(__file__).resolve().parents[2] / "locales"


@lru_cache(maxsize=1)
def _idiomas() -> tuple[dict[str, str], ...]:
    return tuple(idiomas_interfaz(LOCALES))


registro = logging.getLogger("entrenamodelosml.acceso")


def _abrir_sesion(request: Request, respuesta: Response, s: Session, usuario_id=None, proyecto_id=None) -> None:
    cfg = request.app.state.config
    token = nuevo_token()
    s.add(Sesion(token_hash=huella(token), usuario_id=usuario_id, proyecto_id=proyecto_id,
                 expira=ahora() + timedelta(hours=cfg.duracion_sesion_horas), ip=ip_cliente(request)))
    s.execute(delete(Sesion).where(Sesion.expira < ahora()))
    respuesta.set_cookie(COOKIE, token, httponly=True, samesite="lax", secure=cfg.cookie_segura,
                         max_age=cfg.duracion_sesion_horas * 3600, path="/")


def _comprobar_bloqueo(request: Request, s: Session, identidad: str) -> None:
    cfg = request.app.state.config
    if bloqueado(s, identidad, ip_cliente(request), cfg.intentos_max, cfg.ventana_intentos_minutos):
        raise ErrorApi(429, "demasiados_intentos", minutos=cfg.ventana_intentos_minutos)


@router.get("/estado")
def estado(request: Request, s: Session = BD):
    cfg = request.app.state.config
    # Con cuentas pero sin administrador (la copia de un centro) no sale el asistente: se crea por consola.
    hay_cuentas = s.scalar(select(func.count()).select_from(Usuario)) > 0
    return {"version": __version__, "version_nueva": versiones.nueva(cfg), "instalado": hay_cuentas,
            "alta_alumnado": cfg.alta_alumnado,
            "idioma": cfg.idioma, "idiomas": list(_idiomas()), "max_archivo": cfg.max_archivo_mb * 1024 * 1024,
            "max_zip": cfg.max_archivo_mb * 1024 * 1024 * FACTOR_ZIP, "max_paquete": paquetes.MAX_BYTES}


@router.post("/instalacion/admin", status_code=201)
def crear_primer_admin(datos: NuevoAdmin, request: Request, respuesta: Response, s: Session = BD):
    """Solo funciona mientras no exista ninguna cuenta (asistente de primera instalación)."""
    if s.scalar(select(func.count()).select_from(Usuario)) > 0:
        raise ErrorApi(409, "ya_instalado")
    centro = s.scalar(select(Centro).order_by(Centro.id))
    if centro is None:
        centro = Centro(nombre=NOMBRE_CENTRO_POR_DEFECTO, ajustes={})
        s.add(centro)
        s.flush()
    u = Usuario(usuario=datos.usuario.lower(), nombre=datos.nombre, clave_hash=cifrar_clave(datos.clave), rol="admin",
                centro_id=centro.id)
    s.add(u)
    s.flush()
    _abrir_sesion(request, respuesta, s, usuario_id=u.id)
    auditoria.anotar_actor(usuario=u)
    auditoria.anotar_cuenta(u)
    registro.info("Primer administrador creado: %s", u.usuario)
    return SalidaUsuario.model_validate(u)


@router.post("/sesion/usuario")
def entrar_usuario(datos: EntradaUsuario, request: Request, respuesta: Response, s: Session = BD):
    identidad = f"usuario:{datos.usuario.lower()}"
    auditoria.anotar(usuario=datos.usuario)
    _comprobar_bloqueo(request, s, identidad)
    u = s.scalar(select(Usuario).where(Usuario.usuario == datos.usuario.lower()))
    if u is not None:
        auditoria.anotar_actor(usuario=u)  # también si la contraseña no es: el intento es sobre esa cuenta
    ok = comprobar_clave(u.clave_hash if u else None, datos.clave) and u is not None and u.activo
    registrar_intento(s, identidad, ip_cliente(request), ok)
    registro.info("Acceso de usuario %s desde %s: %s", datos.usuario, ip_cliente(request), "correcto" if ok else "fallido")
    if not ok:
        s.commit()  # el intento fallido debe quedar guardado aunque se lance el error
        raise ErrorApi(401, "credenciales_incorrectas")
    if u.rol != "admin" and not centro_activo(u.centro):
        # Solo se dice a quien acierta la contraseña: así no se descubre qué cuentas existen.
        s.commit()
        registro.info("Usuario %s: su centro está deshabilitado", u.usuario)
        raise ErrorApi(403, "centro_deshabilitado")
    _abrir_sesion(request, respuesta, s, usuario_id=u.id)
    return {"tipo": "usuario", "usuario": SalidaUsuario.model_validate(u)}


@router.post("/sesion/proyecto")
def entrar_proyecto(datos: EntradaProyecto, request: Request, respuesta: Response, s: Session = BD):
    nombre = normalizar_nombre(datos.nombre)
    identidad = f"proyecto:{nombre}"
    auditoria.anotar(perfil="alumnado", usuario=" ".join(datos.nombre.split()))
    _comprobar_bloqueo(request, s, identidad)
    # El nombre es único dentro de cada centro: vale el proyecto cuya clave coincide (ADR 0015).
    candidatos = s.scalars(select(Proyecto).where(Proyecto.nombre_normalizado == nombre)
                           .order_by(Proyecto.id)).all()
    if not candidatos:
        comprobar_clave(None, datos.clave)  # mismo tiempo de respuesta que con un proyecto
    con_clave = [p for p in candidatos if comprobar_clave(p.clave_hash, datos.clave) and not p.archivado]
    coinciden = [p for p in con_clave if centro_activo(p.centro)]
    if len(coinciden) > 1:
        registro.warning("Proyecto %s: mismo nombre y clave en varios centros", nombre)
        raise ErrorApi(409, "proyecto_ambiguo")
    p = coinciden[0] if coinciden else None
    if p is None and con_clave:   # clave correcta, pero de un centro deshabilitado
        auditoria.anotar_actor(proyecto=con_clave[0])
        registrar_intento(s, identidad, ip_cliente(request), True)
        s.commit()
        registro.info("Proyecto %s: su centro está deshabilitado", nombre)
        raise ErrorApi(403, "centro_deshabilitado")
    if p is not None or len(candidatos) == 1:
        auditoria.anotar_actor(proyecto=p or candidatos[0])
    ok = p is not None
    registrar_intento(s, identidad, ip_cliente(request), ok)
    registro.info("Acceso al proyecto %s desde %s: %s", nombre, ip_cliente(request), "correcto" if ok else "fallido")
    if not ok:
        s.commit()
        raise ErrorApi(401, "credenciales_incorrectas")
    p.ultimo_acceso = ahora()
    _abrir_sesion(request, respuesta, s, proyecto_id=p.id)
    return {"tipo": "proyecto", "proyecto": salida_proyecto(request.app.state.config.datos, p)}


@router.get("/sesion")
def quien_soy(request: Request, a: Actual = Depends(actual)):
    if a.usuario:
        return {"tipo": "usuario", "usuario": SalidaUsuario.model_validate(a.usuario)}
    if a.proyecto:
        return {"tipo": "proyecto", "proyecto": salida_proyecto(request.app.state.config.datos, a.proyecto)}
    return {"tipo": None}


@router.delete("/sesion", status_code=204)
def salir(request: Request, respuesta: Response, a: Actual = Depends(actual), s: Session = BD):
    token = request.cookies.get(COOKIE)
    if token:
        s.execute(delete(Sesion).where(Sesion.token_hash == huella(token)))
    respuesta.delete_cookie(COOKIE, path="/")


@router.put("/sesion/clave", status_code=204)
def cambiar_clave_propia(datos: CambioClavePropia, request: Request, u: Usuario = Depends(docente),
                         s: Session = BD):
    if not comprobar_clave(u.clave_hash, datos.actual):
        raise ErrorApi(400, "clave_actual_incorrecta")
    u = s.merge(u)
    u.clave_hash = cifrar_clave(datos.nueva)
    # Se cierran las demás sesiones del usuario.
    actual_hash = huella(request.cookies.get(COOKIE, ""))
    s.execute(delete(Sesion).where(Sesion.usuario_id == u.id, Sesion.token_hash != actual_hash))


@router.put("/sesion/perfil")
def cambiar_perfil(datos: CambioPerfil, u: Usuario = Depends(docente), s: Session = BD):
    """Idioma y estilo por defecto del docente (y del alumnado de sus grupos)."""
    if datos.idioma is not None and datos.idioma not in {i["codigo"] for i in _idiomas()}:
        raise ErrorApi(422, "datos_no_validos", campo="idioma")
    u = s.merge(u)
    auditoria.anotar(campos=sorted(datos.model_fields_set))
    u.idioma, u.estilo_base, u.estilo_color = datos.idioma, datos.estilo_base, datos.estilo_color
    s.flush()
    return SalidaUsuario.model_validate(u)


@router.get("/operaciones/{op}")
def progreso_operacion(op: str, request: Request, a: Actual = Depends(actual)):
    """Progreso de una importación o exportación en marcha (ver operaciones.py)."""
    from .. import operaciones

    if a.usuario is None and a.proyecto is None:
        raise ErrorApi(401, "no_autenticado")
    datos = operaciones.leer(request.app.state.config, op)
    if datos is None:
        raise ErrorApi(404, "no_encontrado")
    return datos
