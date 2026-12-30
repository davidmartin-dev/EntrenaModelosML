"""Panel de administración (solo administrador): estado del servidor, ajustes y perfil de
recursos, instalación de módulos y exportadores desde .zip, caducidad de proyectos, copias de
seguridad y migración de la base de datos de SQLite a MySQL/MariaDB.

Las operaciones largas (copias, migración) se hacen en un hilo aparte: la petición devuelve un
identificador de tarea y la web pregunta por /api/admin/tareas/{id} hasta que termina. El
servidor web es un único proceso, así que basta con guardar las tareas en memoria.
"""

from __future__ import annotations

import logging
import secrets
import threading
from pathlib import Path

from fastapi import APIRouter, Body, Depends, File, Form, Request, UploadFile
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
from sqlalchemy import func, select
from sqlalchemy.engine import make_url
from sqlalchemy.orm import Session

from .. import ajustes, auditoria, caducidad, copias, exportadores, paquetes, sistema
from .. import modulos as mods
from .. import permisos
from ..dependencias import admin, bd, gestor
from ..errores import ErrorApi, no_encontrado
from ..modelos import ESTADOS_ACTIVOS, Modelo, Modulo, Trabajo, Usuario
from . import entrenamiento

router = APIRouter(prefix="/api/admin", tags=["administración"])
registro = logging.getLogger("entrenamodelosml.administracion")


def _cfg(request: Request):
    return request.app.state.config


# --- Tareas en segundo plano -------------------------------------------------------------------

_tareas: dict[str, dict] = {}
_cerrojo = threading.Lock()


def _hay_tarea(tipo: str) -> bool:
    with _cerrojo:
        return any(t["tipo"] == tipo and t["estado"] == "en_curso" for t in _tareas.values())


def lanzar_tarea(tipo: str, funcion, autor: str, centro_id: int | None = None, *, cfg) -> str:
    """Ejecuta funcion(avance) en un hilo. avance(hechos, total, fase) actualiza el progreso.
    Las tareas de un centro (`centro_id`) también las ve su director. La petición que la lanza queda
    en la auditoría; si después falla, se añade el fallo."""
    if _hay_tarea(tipo):
        raise ErrorApi(409, "tarea_en_curso")
    id_ = secrets.token_hex(8)
    with _cerrojo:
        # Se olvidan las terminadas más antiguas para no acumular.
        for k in [k for k, t in _tareas.items() if t["estado"] != "en_curso"][:-20]:
            del _tareas[k]
        _tareas[id_] = {"id": id_, "tipo": tipo, "estado": "en_curso", "hechos": 0, "total": 0,
                        "fase": "", "resultado": None, "error": "", "autor": autor,
                        "centro_id": centro_id}

    suceso = {**auditoria.en_curso(), "error": "error.inesperado"}

    def avance(hechos, total, fase=""):
        with _cerrojo:
            _tareas[id_].update(hechos=hechos, total=total, fase=fase)

    def ejecutar():
        try:
            resultado = funcion(avance)
            estado, error = "correcto", ""
        except Exception as e:  # se muestra en el panel y queda en el registro
            registro.exception("La tarea %s ha fallado", tipo)
            resultado, estado, error = None, "fallido", f"{type(e).__name__}: {e}"[:500]
            auditoria.registrar(cfg.carpeta_registros, "bd_migrada" if tipo == "migracion" else "copia_creada",
                                False, **suceso)
        with _cerrojo:
            _tareas[id_].update(estado=estado, resultado=resultado, error=error)

    threading.Thread(target=ejecutar, daemon=True, name=f"tarea-{tipo}").start()
    return id_


@router.get("/tareas/{id_}")
def ver_tarea(id_: str, yo: Usuario = Depends(gestor)):
    with _cerrojo:
        t = _tareas.get(id_)
        if t is None or not (permisos.es_admin(yo) or (t["centro_id"] is not None and t["centro_id"] == yo.centro_id)):
            raise no_encontrado()
        return dict(t)


# --- Estado del servidor y ajustes -------------------------------------------------------------

@router.get("/estado")
def estado(request: Request, _: Usuario = Depends(admin), s: Session = Depends(bd)):
    return sistema.estado(_cfg(request), s)


@router.get("/ajustes")
def ver_ajustes(request: Request, _: Usuario = Depends(admin), s: Session = Depends(bd)):
    cfg = _cfg(request)
    return {"valores": ajustes.actuales(cfg), "perfiles": ajustes.PERFILES,
            "recomendacion": ajustes.recomendacion(), "al_reiniciar": sorted(ajustes.AL_REINICIAR),
            "limites": {k: [v[2], v[3]] for k, v in ajustes.NUMERICOS.items()},
            "desde_panel": sorted(ajustes.guardados(s))}


@router.patch("/ajustes")
def cambiar_ajustes(request: Request, cambios: dict = Body(...), yo: Usuario = Depends(admin),
                    s: Session = Depends(bd)):
    cfg = _cfg(request)
    auditoria.anotar(campos=sorted(cambios))
    try:
        reiniciar = ajustes.guardar(cfg, s, cambios, yo.usuario)
    except KeyError as e:
        raise ErrorApi(422, "ajuste_no_valido", ajuste=str(e).strip("'")) from None
    except (ValueError, TypeError) as e:
        raise ErrorApi(422, "ajuste_no_valido", ajuste=str(e).split(":")[0]) from None
    s.commit()
    registro.info("%s cambia los ajustes: %s", yo.usuario, ", ".join(sorted(cambios)))
    return {"valores": ajustes.actuales(cfg), "reiniciar": reiniciar}


# --- Módulos de algoritmos y exportadores ------------------------------------------------------

@router.post("/paquetes", status_code=201)
def instalar_paquete(request: Request, archivo: UploadFile = File(...), reemplazar: bool = Form(False),
                     yo: Usuario = Depends(admin), s: Session = Depends(bd)):
    """Instala un algoritmo o un exportador desde un .zip. Un algoritmo queda deshabilitado
    hasta pasar la prueba, que se encola sola si tiene sus dependencias."""
    cfg = _cfg(request)
    tmp = Path(cfg.datos) / "tmp"
    tmp.mkdir(parents=True, exist_ok=True)
    ruta = tmp / f"subida-{secrets.token_hex(6)}.zip"
    try:
        with open(ruta, "wb") as f:
            total = 0
            while bloque := archivo.file.read(1 << 20):
                total += len(bloque)
                if total > paquetes.MAX_BYTES:
                    raise ErrorApi(413, "paquete_demasiado_grande")
                f.write(bloque)
        info = paquetes.instalar(cfg, ruta, reemplazar=reemplazar)
    except paquetes.ErrorPaquete as e:
        raise ErrorApi(409 if e.clave == "paquete_ya_instalado" else 422, e.clave, **e.datos) from None
    finally:
        ruta.unlink(missing_ok=True)
    auditoria.anotar(modulo=info["id"], elemento=f"{info['id']} {info['version']}")
    registro.info("%s instala el %s %s %s", yo.usuario, info["tipo"], info["id"], info["version"])
    info["trabajo_prueba"] = None
    if info["tipo"] == "algoritmo":
        mods.sincronizar(s, cfg.datos)
        fila = s.get(Modulo, info["id"])
        if info["reemplazado"]:
            fila.habilitado, fila.prueba, fila.prueba_mensaje, fila.probado = False, "sin_probar", "", None
        s.commit()
        if not info["dependencias_que_faltan"]:
            # Si ya había una prueba en cola (al sustituirlo), esa misma probará el código nuevo.
            pendiente = s.scalar(select(Trabajo).where(Trabajo.tipo == "probar_modulo", Trabajo.modulo_id == info["id"],
                                                       Trabajo.estado.in_(ESTADOS_ACTIVOS)))
            if pendiente is not None:
                fila.prueba = "probando"
                s.commit()
            info["trabajo_prueba"] = pendiente.id if pendiente else \
                entrenamiento.probar_modulo(info["id"], request, yo, s)["id"]
    info["puede_instalar_dependencias"] = cfg.modulos_instalar_dependencias
    return info


@router.delete("/modulos/{id_}", status_code=204)
def eliminar_modulo(id_: str, request: Request, yo: Usuario = Depends(admin), s: Session = Depends(bd)):
    """Elimina un módulo instalado. Los modelos ya entrenados con él se conservan, pero no se
    podrán probar ni descargar hasta que se vuelva a instalar."""
    auditoria.anotar(modulo=id_)
    fila = s.get(Modulo, id_)
    if fila is None:
        raise no_encontrado()
    if fila.integrado:
        raise ErrorApi(409, "paquete_integrado", id=id_)
    if s.scalar(select(Trabajo).where(Trabajo.modulo_id == id_, Trabajo.estado.in_(ESTADOS_ACTIVOS))):
        raise ErrorApi(409, "modulo_en_uso")
    try:
        paquetes.eliminar(_cfg(request), "algoritmo", id_)
    except paquetes.ErrorPaquete as e:
        raise ErrorApi(409, e.clave, **e.datos) from None
    mods.sincronizar(s, _cfg(request).datos)
    s.commit()
    registro.info("%s elimina el módulo %s", yo.usuario, id_)


def _paquetes_pip_de(s: Session, id_: str) -> list[str]:
    fila = s.get(Modulo, id_)
    if fila is None or not fila.ruta:
        raise no_encontrado()
    try:
        manifiesto = mods.leer_manifiesto(Path(fila.ruta))
        return paquetes.paquetes_pip(manifiesto)
    except mods.ErrorManifiesto:
        raise ErrorApi(409, "modulo_roto") from None
    except paquetes.ErrorPaquete as e:
        raise ErrorApi(422, e.clave, **e.datos) from None


@router.get("/modulos/{id_}/dependencias")
def ver_dependencias(id_: str, _: Usuario = Depends(admin), s: Session = Depends(bd)):
    fila = s.get(Modulo, id_)
    if fila is None:
        raise no_encontrado()
    manifiesto = mods.leer_manifiesto(Path(fila.ruta)) if fila.ruta else {}
    try:
        opciones = paquetes.opciones_pip(manifiesto)
    except paquetes.ErrorPaquete as e:
        raise ErrorApi(422, e.clave, **e.datos) from None
    return {"paquetes": _paquetes_pip_de(s, id_), "opciones": opciones,
            "espacio_mb": manifiesto.get("espacio_dependencias_mb"),
            "faltan": mods.dependencias_que_faltan(manifiesto), "instalacion": paquetes.estado_pip(id_)}


@router.post("/modulos/{id_}/dependencias", status_code=202)
def instalar_dependencias(id_: str, request: Request, yo: Usuario = Depends(admin), s: Session = Depends(bd)):
    """Instala con pip los paquetes del módulo y, si todo va bien, encola su prueba."""
    auditoria.anotar(modulo=id_)
    cfg = _cfg(request)
    if not cfg.modulos_instalar_dependencias:
        raise ErrorApi(403, "dependencias_desactivadas")
    lista = _paquetes_pip_de(s, id_)
    if not lista:
        raise ErrorApi(409, "sin_dependencias")
    fabrica = request.app.state.fabrica

    def al_terminar(ok: bool):
        if not ok:
            return
        with fabrica() as s2:
            mods.sincronizar(s2, cfg.datos)
            s2.commit()
            fila = s2.get(Modulo, id_)
            if fila is not None and fila.prueba != "fallido":
                entrenamiento.probar_modulo(id_, request, yo, s2)

    try:
        opciones = paquetes.opciones_pip(mods.leer_manifiesto(Path(s.get(Modulo, id_).ruta)))
        paquetes.instalar_dependencias(cfg, id_, lista, al_terminar, opciones)
    except paquetes.ErrorPaquete as e:
        raise ErrorApi(409, e.clave, **e.datos) from None
    registro.info("%s instala las dependencias de %s: %s", yo.usuario, id_, " ".join(lista))
    return {"paquetes": lista, "instalacion": paquetes.estado_pip(id_)}


def _salida_exportador(cfg, id_: str, carpeta: Path, idioma: str) -> dict:
    instalado = carpeta.parent == exportadores.carpeta_instalados(cfg.datos)
    d = {"id": id_, "instalado": instalado, "integrado": not instalado,
         "habilitado": id_ not in cfg.exportadores_deshabilitados, "error": ""}
    try:
        m = exportadores.leer_manifiesto(carpeta)
        d.update(version=m["version"], nombre=exportadores.texto(m, "nombre", idioma, id_),
                 descripcion=exportadores.texto(m, "descripcion", idioma), destinos=m["destinos"], tipos=m["tipos"],
                 experimental=bool(m.get("experimental")), faltan=mods.dependencias_que_faltan(m))
    except mods.ErrorManifiesto as e:
        d.update(version="", nombre=id_, descripcion="", destinos=[], tipos=[], error="; ".join(e.problemas), faltan=[])
    d["instalacion"] = paquetes.estado_pip("exportador:" + id_)
    d["sustituye_integrado"] = instalado and (exportadores.CARPETA_INTEGRADOS / id_ / "manifest.toml").exists()
    return d


@router.get("/exportadores")
def listar_exportadores(request: Request, _: Usuario = Depends(admin)):
    cfg = _cfg(request)
    idioma = request.query_params.get("idioma", "es")[:5]
    salida = [_salida_exportador(cfg, id_, c, idioma) for id_, c in exportadores.carpetas(cfg.datos).items()]
    salida.sort(key=lambda d: (d["instalado"], d["id"]))
    # Qué exportador atiende cada destino, según el tipo de proyecto (el primero por orden entre los habilitados).
    usados = {(d, m["id"]) for tipo in mods.TIPOS
              for d, (m, _) in exportadores.por_destino(cfg.datos, cfg.exportadores_deshabilitados, tipo).items()}
    for d in salida:
        d["atiende"] = sorted(dest for dest, i in usados if i == d["id"])
    return {"exportadores": salida, "carpeta": str(exportadores.carpeta_instalados(cfg.datos))}


class CambioExportador(BaseModel):
    habilitado: bool


@router.patch("/exportadores/{id_}")
def cambiar_exportador(id_: str, datos: CambioExportador, request: Request, yo: Usuario = Depends(admin),
                       s: Session = Depends(bd)):
    cfg = _cfg(request)
    carpeta = exportadores.carpetas(cfg.datos).get(id_)
    if carpeta is None:
        raise no_encontrado()
    auditoria.anotar(modulo=id_, tipo="modulo_habilitado" if datos.habilitado else "modulo_deshabilitado")
    lista = set(cfg.exportadores_deshabilitados)
    (lista.discard if datos.habilitado else lista.add)(id_)
    ajustes.guardar(cfg, s, {"exportadores_deshabilitados": sorted(lista)}, yo.usuario)
    s.commit()
    registro.info("%s %s el exportador %s", yo.usuario, "habilita" if datos.habilitado else "deshabilita", id_)
    return _salida_exportador(cfg, id_, carpeta, request.query_params.get("idioma", "es")[:5])


def _manifiesto_exportador(cfg, id_: str) -> dict:
    carpeta = exportadores.carpetas(cfg.datos).get(id_)
    if carpeta is None:
        raise no_encontrado()
    try:
        return exportadores.leer_manifiesto(carpeta)
    except mods.ErrorManifiesto:
        raise ErrorApi(409, "modulo_roto") from None


@router.get("/exportadores/{id_}/dependencias")
def ver_dependencias_exportador(id_: str, request: Request, _: Usuario = Depends(admin)):
    m = _manifiesto_exportador(_cfg(request), id_)
    try:
        lista, opciones = paquetes.paquetes_pip(m), paquetes.opciones_pip(m)
    except paquetes.ErrorPaquete as e:
        raise ErrorApi(422, e.clave, **e.datos) from None
    return {"paquetes": lista, "opciones": opciones, "espacio_mb": m.get("espacio_dependencias_mb"), "faltan": mods.dependencias_que_faltan(m),
            "instalacion": paquetes.estado_pip("exportador:" + id_)}


@router.post("/exportadores/{id_}/dependencias", status_code=202)
def instalar_dependencias_exportador(id_: str, request: Request, yo: Usuario = Depends(admin)):
    """Instala con pip los paquetes que necesita un exportador (p. ej. PyTorch para ESP-DL)."""
    auditoria.anotar(modulo=id_)
    cfg = _cfg(request)
    if not cfg.modulos_instalar_dependencias:
        raise ErrorApi(403, "dependencias_desactivadas")
    m = _manifiesto_exportador(cfg, id_)
    try:
        lista, opciones = paquetes.paquetes_pip(m), paquetes.opciones_pip(m)
        if not lista:
            raise ErrorApi(409, "sin_dependencias")
        paquetes.instalar_dependencias(cfg, "exportador:" + id_, lista, None, opciones)
    except paquetes.ErrorPaquete as e:
        raise ErrorApi(409, e.clave, **e.datos) from None
    registro.info("%s instala las dependencias del exportador %s: %s", yo.usuario, id_, " ".join(lista))
    return {"paquetes": lista, "instalacion": paquetes.estado_pip("exportador:" + id_)}


@router.delete("/exportadores/{id_}", status_code=204)
def eliminar_exportador(id_: str, request: Request, yo: Usuario = Depends(admin), s: Session = Depends(bd)):
    auditoria.anotar(modulo=id_)
    cfg = _cfg(request)
    try:
        paquetes.eliminar(cfg, "exportador", id_)
    except paquetes.ErrorPaquete as e:
        raise ErrorApi(409 if e.clave == "paquete_integrado" else 404, e.clave, **e.datos) from None
    if id_ in cfg.exportadores_deshabilitados and id_ not in exportadores.carpetas(cfg.datos):
        ajustes.guardar(cfg, s, {"exportadores_deshabilitados":
                                 [x for x in cfg.exportadores_deshabilitados if x != id_]}, yo.usuario)
        s.commit()
    registro.info("%s elimina el exportador %s", yo.usuario, id_)


@router.get("/modulos/{id_}/uso")
def uso_modulo(id_: str, _: Usuario = Depends(admin), s: Session = Depends(bd)):
    """Cuántos modelos se han entrenado con el módulo (para avisar antes de eliminarlo)."""
    return {"modelos": s.scalar(select(func.count()).select_from(Modelo).where(Modelo.modulo_id == id_)) or 0}


# --- Caducidad de proyectos --------------------------------------------------------------------

def resumen_proyecto(p) -> dict:
    return {"id": p.id, "nombre": p.nombre, "grupo": p.grupo.nombre if p.grupo else "",
            "centro": p.centro.nombre if p.centro else "",
            "ultimo_acceso": p.ultimo_acceso, "creado": p.creado, "archivado_el": p.archivado_el}


@router.get("/caducidad")
def ver_caducidad(request: Request, archivar_dias: int | None = None, borrar_dias: int | None = None,
                  _: Usuario = Depends(admin), s: Session = Depends(bd)):
    """Proyectos que se archivarían y borrarían con estos días (o con los ajustes actuales)."""
    for v in (archivar_dias, borrar_dias):
        if v is not None and not 0 <= v <= 3650:
            raise ErrorApi(422, "ajuste_no_valido", ajuste="caducidad")
    r = caducidad.revisar(_cfg(request), s, archivar_dias=archivar_dias, borrar_dias=borrar_dias)
    return {"archivar": [resumen_proyecto(p) for p in r["archivar"]],
            "borrar": [resumen_proyecto(p) for p in r["borrar"]]}


@router.post("/caducidad/aplicar")
def aplicar_caducidad(request: Request, yo: Usuario = Depends(admin), s: Session = Depends(bd)):
    registro.info("%s aplica la caducidad de proyectos", yo.usuario)
    return caducidad.aplicar(_cfg(request), s)


# --- Copias de seguridad -----------------------------------------------------------------------

@router.get("/copias")
def listar_copias(request: Request, _: Usuario = Depends(admin)):
    cfg = _cfg(request)
    return {"copias": copias.listar(cfg), "carpeta": str(copias.carpeta(cfg)),
            "en_curso": _hay_tarea("copia")}


@router.post("/copias", status_code=202)
def crear_copia(request: Request, yo: Usuario = Depends(admin)):
    cfg, motor = _cfg(request), request.app.state.motor

    def hacer(avance):
        ruta = copias.crear(cfg, motor, avance=avance)
        copias.podar(cfg, cfg.copias_conservar)
        return {"nombre": ruta.name, "tamano": ruta.stat().st_size}

    registro.info("%s crea una copia de seguridad", yo.usuario)
    return {"tarea": lanzar_tarea("copia", hacer, yo.usuario, cfg=cfg)}


@router.get("/copias/{nombre}")
def descargar_copia(nombre: str, request: Request, _: Usuario = Depends(admin)):
    ruta = copias.ruta_valida(_cfg(request), nombre)
    if ruta is None:
        raise no_encontrado()
    auditoria.anotar(elemento=nombre)
    return FileResponse(ruta, media_type="application/zip", filename=nombre)


@router.delete("/copias/{nombre}", status_code=204)
def borrar_copia(nombre: str, request: Request, yo: Usuario = Depends(admin)):
    ruta = copias.ruta_valida(_cfg(request), nombre)
    if ruta is None:
        raise no_encontrado()
    auditoria.anotar(elemento=nombre)
    ruta.unlink()
    registro.info("%s borra la copia %s", yo.usuario, nombre)


# --- Base de datos -----------------------------------------------------------------------------

class DatosMysql(BaseModel):
    servidor: str = Field("localhost", min_length=1, max_length=255, pattern=r"^[A-Za-z0-9.\-_:]+$")
    puerto: int = Field(3306, ge=1, le=65535)
    base: str = Field(..., min_length=1, max_length=64, pattern=r"^[A-Za-z0-9_\-$]+$")
    usuario: str = Field(..., min_length=1, max_length=80)
    clave: str = Field("", max_length=200)
    prefijo: str = Field("", max_length=20, pattern=r"^([a-z][a-z0-9_]*)?$")

    def url(self) -> str:
        return copias.url_mysql(self.servidor, self.puerto, self.base, self.usuario, self.clave, self.prefijo)


@router.get("/bd")
def ver_bd(request: Request, _: Usuario = Depends(admin)):
    return sistema._base_datos(_cfg(request))


@router.post("/bd/probar")
def probar_bd(datos: DatosMysql, _: Usuario = Depends(admin)):
    try:
        return copias.probar_conexion(datos.url())
    except Exception as e:  # error de conexión: se enseña sin la contraseña
        raise ErrorApi(422, "bd_conexion", motivo=_sin_clave(str(e), datos.clave)) from None


def _sin_clave(texto: str, clave: str) -> str:
    texto = texto.split("\n(Background")[0][:400]
    return texto.replace(clave, "***") if clave else texto


@router.post("/bd/migrar", status_code=202)
def migrar_bd(datos: DatosMysql, request: Request, yo: Usuario = Depends(admin)):
    """Copia la base de datos SQLite actual a MySQL/MariaDB. El servidor sigue usando SQLite
    hasta que se cambie config.toml y se reinicie (el panel enseña la línea que hay que poner)."""
    cfg = _cfg(request)
    if make_url(cfg.url_bd).get_backend_name() != "sqlite":
        raise ErrorApi(409, "bd_ya_mysql")
    destino = datos.url()
    auditoria.anotar(elemento=f"{datos.servidor}/{datos.base}")

    def hacer(avance):
        try:
            r = copias.migrar(cfg.url_bd, destino, avance=avance)
        except Exception as e:
            raise RuntimeError(_sin_clave(str(e), datos.clave)) from None
        r["linea"] = copias.lineas_config(destino)
        return r

    registro.info("%s migra la base de datos a mysql://%s@%s/%s", yo.usuario, datos.usuario, datos.servidor,
                  datos.base)
    return {"tarea": lanzar_tarea("migracion", hacer, yo.usuario, cfg=cfg)}
