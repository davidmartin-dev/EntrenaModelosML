"""Editor de clases y ejemplos de un proyecto.

Pueden usarlo el alumnado con la sesión de ese proyecto, el docente del grupo y el
administrador. Todas las rutas cuelgan de /api/proyectos/{pid}/.
"""

from __future__ import annotations

import logging
import re
from pathlib import Path

from fastapi import APIRouter, Depends, File, Form, Query, Request, UploadFile
from fastapi.responses import FileResponse, Response
from pydantic import BaseModel, Field
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from starlette.background import BackgroundTask

from .. import ejemplos as ej
from .. import cyberpi, kits, medios, microbit
from ..kits import arduino as kit_arduino
from ..kits import microbit as kit_microbit
from ..operaciones import Avance
from ..dependencias import Actual, actual, bd
from ..informes import salida_proyecto
from .. import auditoria, permisos
from ..errores import ErrorApi, no_autenticado, no_encontrado
from ..modelos import Clase, Muestra, Proyecto

router = APIRouter(prefix="/api/proyectos/{pid}", tags=["clases y ejemplos"])
registro = logging.getLogger("entrenamodelosml.datos")

ORIGENES = {"archivo", "camara", "microfono", "zip", "frases"}
MAX_IDS = 5000


# --- Esquemas ----------------------------------------------------------------------------

class NuevaClase(BaseModel):
    nombre: str = Field(min_length=1, max_length=ej.MAX_NOMBRE_CLASE)


class CambioClase(BaseModel):
    nombre: str = Field(min_length=1, max_length=ej.MAX_NOMBRE_CLASE)


class OrdenClases(BaseModel):
    ids: list[int] = Field(max_length=ej.MAX_CLASES)


class Frases(BaseModel):
    texto: str = Field(min_length=1, max_length=500_000)


class Seleccion(BaseModel):
    ids: list[int] = Field(min_length=1, max_length=MAX_IDS)


class Mover(Seleccion):
    clase_id: int


# --- Permisos ----------------------------------------------------------------------------

def proyecto_accesible(pid: int, a: Actual = Depends(actual), s: Session = Depends(bd)) -> Proyecto:
    if a.proyecto is None and a.usuario is None:
        raise no_autenticado()
    p = s.get(Proyecto, pid)
    if p is None:
        raise no_encontrado()
    permisos.proyecto_visible(a, p)
    auditoria.anotar_proyecto(p)
    return p


def proyecto_editable(p: Proyecto = Depends(proyecto_accesible)) -> Proyecto:
    if p.archivado:
        raise ErrorApi(409, "proyecto_archivado")
    return p


def _clase(s: Session, p: Proyecto, cid: int) -> Clase:
    c = s.get(Clase, cid)
    if c is None or c.proyecto_id != p.id:
        raise no_encontrado()
    return c


def _muestras(s: Session, p: Proyecto, ids: list[int]) -> list[Muestra]:
    ms = s.scalars(select(Muestra).where(Muestra.proyecto_id == p.id, Muestra.id.in_(set(ids)))).all()
    if not ms:
        raise no_encontrado()
    return list(ms)


def _salida_clase(c: Clase, num: int) -> dict:
    return {"id": c.id, "nombre": c.nombre, "orden": c.orden, "num_ejemplos": num}


def _salida_muestra(m: Muestra) -> dict:
    return {"id": m.id, "clase_id": m.clase_id, "clase_nombre": m.clase_nombre, "extension": m.extension,
            "ancho": m.ancho, "alto": m.alto, "duracion": m.duracion, "texto": m.texto, "origen": m.origen,
            "nombre_original": m.nombre_original, "bytes": m.bytes, "creada": m.creada,
            "papelera_desde": m.papelera_desde}


def _cfg(request: Request):
    return request.app.state.config


@router.get("")
def ver_proyecto(request: Request, p: Proyecto = Depends(proyecto_accesible)):
    return salida_proyecto(_cfg(request).datos, p)


# --- Resumen y clases --------------------------------------------------------------------

@router.get("/clases")
def listar_clases(request: Request, p: Proyecto = Depends(proyecto_accesible), s: Session = Depends(bd)):
    cuentas = dict(s.execute(select(Muestra.clase_id, func.count()).where(
        Muestra.proyecto_id == p.id, Muestra.en_papelera.is_(False)).group_by(Muestra.clase_id)).all())
    clases = s.scalars(select(Clase).where(Clase.proyecto_id == p.id).order_by(Clase.orden, Clase.id)).all()
    en_papelera = s.scalar(select(func.count()).select_from(Muestra).where(
        Muestra.proyecto_id == p.id, Muestra.en_papelera.is_(True)))
    cfg = _cfg(request)
    return {"clases": [_salida_clase(c, cuentas.get(c.id, 0)) for c in clases],
            "en_papelera": en_papelera, "ocupado": ej.bytes_ocupados(s, p.id), "cuota": ej.cuota_bytes(cfg, p),
            "max_archivo": cfg.max_archivo_mb * 1024 * 1024, "max_zip": cfg.max_archivo_mb * 1024 * 1024 * ej.FACTOR_ZIP,
            "extensiones": sorted(medios.EXTENSIONES[p.tipo]), "tipo": p.tipo, "editable": not p.archivado,
            "columnas": p.columnas}


@router.post("/clases", status_code=201)
def nueva_clase(datos: NuevaClase, p: Proyecto = Depends(proyecto_editable), s: Session = Depends(bd)):
    auditoria.anotar(elemento=datos.nombre)
    try:
        c = ej.crear_clase(s, p.id, datos.nombre)
    except IntegrityError:
        raise ErrorApi(409, "clase_existe") from None
    return _salida_clase(c, 0)


@router.patch("/clases/{cid}")
def renombrar_clase(cid: int, datos: CambioClase, p: Proyecto = Depends(proyecto_editable),
                    s: Session = Depends(bd)):
    c = _clase(s, p, cid)
    nombre = ej.limpiar_nombre_clase(datos.nombre)
    auditoria.anotar(elemento=f"{c.nombre} → {nombre}")
    otra = ej.clase_por_nombre(s, p.id, nombre)
    if otra is not None and otra.id != c.id:
        raise ErrorApi(409, "clase_existe")
    c.nombre = nombre
    s.flush()
    return _salida_clase(c, s.scalar(select(func.count()).select_from(Muestra).where(
        Muestra.clase_id == c.id, Muestra.en_papelera.is_(False))))


@router.put("/clases/orden", status_code=204)
def ordenar_clases(datos: OrdenClases, p: Proyecto = Depends(proyecto_editable), s: Session = Depends(bd)):
    clases = {c.id: c for c in s.scalars(select(Clase).where(Clase.proyecto_id == p.id))}
    if set(datos.ids) != set(clases):
        raise ErrorApi(422, "orden_no_valido")
    auditoria.anotar(campos=["orden"])
    for i, cid in enumerate(datos.ids, start=1):
        clases[cid].orden = i


@router.delete("/clases/{cid}")
def borrar_clase(cid: int, request: Request, p: Proyecto = Depends(proyecto_editable), s: Session = Depends(bd)):
    c = _clase(s, p, cid)
    auditoria.anotar(elemento=c.nombre)
    n = ej.borrar_clase(s, _cfg(request), c)
    auditoria.anotar(n=n)
    registro.info("Proyecto %s: clase %s borrada (%d ejemplos a la papelera)", p.nombre, c.nombre, n)
    return {"a_papelera": n}


# --- Ejemplos ----------------------------------------------------------------------------

@router.get("/clases/{cid}/ejemplos")
def ejemplos_de_clase(cid: int, p: Proyecto = Depends(proyecto_accesible), s: Session = Depends(bd)):
    c = _clase(s, p, cid)
    ms = s.scalars(select(Muestra).where(Muestra.clase_id == c.id, Muestra.en_papelera.is_(False))
                   .order_by(Muestra.id.desc())).all()
    return [_salida_muestra(m) for m in ms]


@router.post("/clases/{cid}/ejemplos", status_code=201)
def subir_ejemplos(cid: int, request: Request, archivos: list[UploadFile] = File(...),
                   origen: str = Form("archivo"), op: str = Form(""), por_palabras: bool = Form(False),
                   p: Proyecto = Depends(proyecto_editable), s: Session = Depends(bd)):
    c = _clase(s, p, cid)
    auditoria.anotar(elemento=c.nombre)
    cfg = _cfg(request)
    origen = origen if origen in ORIGENES else "archivo"
    limite = cfg.max_archivo_mb * 1024 * 1024
    resultado = ej.Resultado()
    leidos = []
    for a in archivos:
        nombre = a.filename or "archivo"
        if nombre.lower().endswith(".zip"):
            contenido = a.file.read(limite * ej.FACTOR_ZIP + 1)
            if len(contenido) > limite * ej.FACTOR_ZIP:
                resultado.rechazar(nombre, "archivo_demasiado_grande")
                continue
            avance = Avance(cfg, op)
            try:
                r = ej.importar_zip(s, cfg, p, contenido, c, "zip", avance)
            finally:
                avance.terminar()
        else:
            contenido = a.file.read(limite + 1)
            leidos.append((nombre, contenido))
            continue
        _sumar(resultado, r)
    if leidos:
        _sumar(resultado, ej.anadir_archivos(s, cfg, p, c, leidos, origen, por_palabras))
    auditoria.anotar(n=resultado.anadidas)
    registro.info("Proyecto %s, clase %s: %d añadidos, %d duplicados, %d rechazados", p.nombre, c.nombre,
                  resultado.anadidas, resultado.duplicadas, len(resultado.rechazadas))
    return resultado.como_dict()


@router.post("/clases/{cid}/frases", status_code=201)
def anadir_frases(cid: int, datos: Frases, request: Request, p: Proyecto = Depends(proyecto_editable),
                  s: Session = Depends(bd)):
    if p.tipo not in ("texto", "numeros"):
        raise ErrorApi(409, "solo_texto")
    c = _clase(s, p, cid)
    resultado = ej.anadir_frases(s, _cfg(request), p, c, datos.texto)
    auditoria.anotar(elemento=c.nombre, n=resultado.anadidas)
    return resultado.como_dict()


class Columnas(BaseModel):
    nombres: list[str] = Field(min_length=1, max_length=medios.MAX_COLUMNAS)


@router.put("/columnas")
def cambiar_columnas(datos: Columnas, request: Request, p: Proyecto = Depends(proyecto_editable),
                     s: Session = Depends(bd)):
    """Nombres de las columnas de un proyecto de números. Su número solo se puede cambiar mientras
    el proyecto no tenga filas (ni en la papelera)."""
    if p.tipo != "numeros":
        raise ErrorApi(409, "solo_numeros")
    nombres = [medios.limpiar_frase(n)[:medios.MAX_NOMBRE_COLUMNA] for n in datos.nombres]
    if any(not n for n in nombres) or len({n.casefold() for n in nombres}) != len(nombres):
        raise ErrorApi(422, "columnas_no_validas")
    hay_filas = s.scalar(select(func.count()).select_from(Muestra).where(Muestra.proyecto_id == p.id)) > 0
    if hay_filas and len(nombres) != len(p.columnas or []):
        raise ErrorApi(409, "columnas_fijas")
    p.columnas = nombres
    auditoria.anotar(campos=["columnas"])
    s.flush()
    return {"columnas": p.columnas}


@router.post("/importar", status_code=201)
def importar(request: Request, archivo: UploadFile = File(...), op: str = Form(""),
             p: Proyecto = Depends(proyecto_editable), s: Session = Depends(bd)):
    """Importa un .zip con una carpeta por clase (o un proyecto exportado) en este proyecto.
    En los de números, también un CSV con una columna «clase»."""
    cfg = _cfg(request)
    limite = cfg.max_archivo_mb * 1024 * 1024 * ej.FACTOR_ZIP
    contenido = archivo.file.read(limite + 1)
    if len(contenido) > limite:
        raise ErrorApi(413, "zip_demasiado_grande")
    avance = Avance(cfg, op)
    nombre = archivo.filename or ""
    try:
        if p.tipo == "numeros" and nombre.lower().endswith((".csv", ".txt")):
            resultado = ej.importar_csv(s, cfg, p, nombre, contenido)
        else:
            resultado = ej.importar_zip(s, cfg, p, contenido, None, avance=avance)
    finally:
        avance.terminar()
    auditoria.anotar(elemento=nombre, n=resultado.anadidas)
    return resultado.como_dict()


def _sumar(total: ej.Resultado, parcial: ej.Resultado) -> None:
    total.anadidas += parcial.anadidas
    total.duplicadas += parcial.duplicadas
    total.rechazadas.extend(parcial.rechazadas[: max(0, 200 - len(total.rechazadas))])
    total.clases_creadas.extend(parcial.clases_creadas)


@router.post("/ejemplos/mover", status_code=204)
def mover_ejemplos(datos: Mover, request: Request, p: Proyecto = Depends(proyecto_editable),
                   s: Session = Depends(bd)):
    destino = _clase(s, p, datos.clase_id)
    muestras = [m for m in _muestras(s, p, datos.ids) if not m.en_papelera]
    auditoria.anotar(elemento=destino.nombre, n=len(muestras))
    ej.mover(s, _cfg(request), muestras, destino)


@router.post("/ejemplos/papelera", status_code=204)
def a_la_papelera(datos: Seleccion, request: Request, p: Proyecto = Depends(proyecto_editable),
                  s: Session = Depends(bd)):
    muestras = _muestras(s, p, datos.ids)
    auditoria.anotar(n=len(muestras))
    ej.enviar_a_papelera(s, _cfg(request), muestras)


@router.get("/ejemplos/{mid}/archivo")
def archivo_de_ejemplo(mid: int, request: Request, p: Proyecto = Depends(proyecto_accesible),
                       s: Session = Depends(bd)):
    m = s.get(Muestra, mid)
    if m is None or m.proyecto_id != p.id:
        raise no_encontrado()
    return _enviar(ej.ruta_muestra(_cfg(request), m))


@router.get("/ejemplos/{mid}/miniatura")
def miniatura_de_ejemplo(mid: int, request: Request, p: Proyecto = Depends(proyecto_accesible),
                         s: Session = Depends(bd)):
    m = s.get(Muestra, mid)
    if m is None or m.proyecto_id != p.id:
        raise no_encontrado()
    cfg = _cfg(request)
    ruta = ej.ruta_miniatura(cfg, m)
    return _enviar(ruta if ruta.exists() else ej.ruta_muestra(cfg, m))


TIPOS_MIME = {".jpg": "image/jpeg", ".wav": "audio/wav", ".txt": "text/plain; charset=utf-8",
              ".csv": "text/csv; charset=utf-8"}


def _enviar(ruta: Path) -> FileResponse:
    if not ruta.exists():
        raise no_encontrado()
    return FileResponse(ruta, media_type=TIPOS_MIME.get(ruta.suffix, "application/octet-stream"),
                        headers={"Cache-Control": "private, max-age=3600"})


# --- Papelera ----------------------------------------------------------------------------

@router.get("/papelera")
def ver_papelera(p: Proyecto = Depends(proyecto_accesible), s: Session = Depends(bd)):
    ms = s.scalars(select(Muestra).where(Muestra.proyecto_id == p.id, Muestra.en_papelera.is_(True))
                   .order_by(Muestra.papelera_desde.desc(), Muestra.id.desc())).all()
    return [_salida_muestra(m) for m in ms]


@router.post("/papelera/restaurar")
def restaurar(datos: Seleccion, request: Request, p: Proyecto = Depends(proyecto_editable),
              s: Session = Depends(bd)):
    muestras = _muestras(s, p, datos.ids)
    auditoria.anotar(n=len(muestras))
    return {"clases_creadas": ej.restaurar(s, _cfg(request), p, muestras)}


@router.post("/papelera/borrar", status_code=204)
def borrar_de_la_papelera(datos: Seleccion, request: Request, p: Proyecto = Depends(proyecto_editable),
                          s: Session = Depends(bd)):
    muestras = [m for m in _muestras(s, p, datos.ids) if m.en_papelera]
    auditoria.anotar(n=len(muestras))
    ej.borrar_definitivamente(s, _cfg(request), muestras)


@router.delete("/papelera")
def vaciar_papelera(request: Request, p: Proyecto = Depends(proyecto_editable), s: Session = Depends(bd)):
    ms = s.scalars(select(Muestra).where(Muestra.proyecto_id == p.id, Muestra.en_papelera.is_(True))).all()
    auditoria.anotar(n=len(ms))
    ej.borrar_definitivamente(s, _cfg(request), list(ms))
    registro.info("Proyecto %s: papelera vaciada (%d ejemplos)", p.nombre, len(ms))
    return {"borrados": len(ms)}


# --- Exportar ----------------------------------------------------------------------------

@router.get("/exportar")
def exportar(request: Request, op: str = "", p: Proyecto = Depends(proyecto_accesible), s: Session = Depends(bd)):
    avance = Avance(_cfg(request), op)
    try:
        ruta = ej.exportar_zip(s, _cfg(request), p, avance)
    finally:
        avance.terminar()
    nombre = "".join(ch if ch.isalnum() or ch in "-_" else "_" for ch in p.nombre) or "proyecto"
    return FileResponse(ruta, media_type="application/zip", filename=f"{nombre}.zip",
                        background=BackgroundTask(ruta.unlink, missing_ok=True))


# --- micro:bit (experimental) ------------------------------------------------------------

@router.get("/microbit")
def sensores_microbit(p: Proyecto = Depends(proyecto_accesible)):
    """Sensores que se pueden registrar con una micro:bit y las columnas que da cada uno."""
    if p.tipo != "numeros":
        raise ErrorApi(409, "solo_numeros")
    return {"sensores": [{"id": x.id, "columnas": list(x.columnas), "solo_radio": x.solo_radio}
                         for x in microbit.SENSORES],
            "elegidos": microbit.sensores_de(p.columnas), "radio": microbit.grupo_radio(p.id)}


@router.get("/microbit/{papel}")
def programa_microbit(papel: str, request: Request, sensores: str = "", radio: int = Query(1, ge=0, le=255),
                      p: Proyecto = Depends(proyecto_accesible), s: Session = Depends(bd)):
    """Proyecto de MakeCode (.mkcd) que registra datos: una placa (`registro`) o una pareja (`emisora` y `receptora`)."""
    if p.tipo != "numeros":
        raise ErrorApi(409, "solo_numeros")
    if papel not in microbit.PAPELES:
        raise no_encontrado()
    clases = s.scalars(select(Clase.nombre).where(Clase.proyecto_id == p.id).order_by(Clase.orden, Clase.id)).all()
    traducir = microbit.traductor(request.query_params.get("idioma", "es")[:5])
    nombre = " ".join(f"{traducir(f'microbit.nombre_{papel}')} {p.nombre}".split())
    try:
        archivos = microbit.proyecto(papel, [x for x in sensores.split(",") if x], list(clases), radio, nombre,
                                     traducir)
    except microbit.ErrorReceta as e:
        raise ErrorApi(422, e.motivo) from None
    auditoria.anotar(elemento=f"micro:bit ({papel})")
    archivo = "_".join(microbit.etiqueta(nombre).split()) or papel
    return Response(microbit.empaquetar(archivos, nombre), media_type="application/octet-stream",
                    headers={"Content-Disposition": f'attachment; filename="{archivo}.mkcd"'})


# --- CyberPi (experimental) --------------------------------------------------------------

@router.get("/cyberpi")
def sensores_cyberpi(p: Proyecto = Depends(proyecto_accesible)):
    """Sensores que se pueden registrar con una CyberPi, por grupos, y las columnas que da cada uno."""
    if p.tipo != "numeros":
        raise ErrorApi(409, "solo_numeros")
    return {"sensores": [{"id": x.id, "grupo": x.grupo, "columnas": list(x.columnas),
                          "maximo": cyberpi.MAX_IGUALES if x.repetible else 1} for x in cyberpi.SENSORES],
            "max_columnas": cyberpi.MAX_COLUMNAS, "elegidos": cyberpi.receta_de(p.columnas)}


@router.get("/cyberpi/{parte}")
def programa_cyberpi(parte: str, request: Request, sensores: str = "", p: Proyecto = Depends(proyecto_accesible),
                     s: Session = Depends(bd)):
    """Lo que hace falta para registrar con una CyberPi: `programa` (proyecto de mBlock con los sensores
    pedidos, p. ej. «distancia:2,luz») o `lector` (página que recibe los datos por el cable)."""
    if p.tipo != "numeros":
        raise ErrorApi(409, "solo_numeros")
    if parte not in ("programa", "lector"):
        raise no_encontrado()
    idioma = request.query_params.get("idioma", "es")[:5]
    traducir = cyberpi.traductor(idioma)
    if parte == "lector":
        idioma = idioma if re.fullmatch(r"[a-z]{2}", idioma) else "es"
        contenido, nombre = cyberpi.lector(idioma, traducir).encode(), "lector.html"
    else:
        clases = s.scalars(select(Clase.nombre).where(Clase.proyecto_id == p.id).order_by(Clase.orden, Clase.id)).all()
        try:
            contenido = cyberpi.proyecto(cyberpi.programa(cyberpi.leer_receta(sensores), list(clases), traducir))
        except cyberpi.ErrorReceta as e:
            raise ErrorApi(422, e.motivo) from None
        nombre = "_".join(cyberpi.etiqueta(f"{traducir('cyberpi.nombre')} {p.nombre}").split()) + ".mblock"
    auditoria.anotar(elemento=f"CyberPi ({parte})")
    return Response(contenido, media_type="application/octet-stream",
                    headers={"Content-Disposition": f'attachment; filename="{nombre}"'})


# --- Kits escolares (experimental) -------------------------------------------------------

@router.get("/kits/arduino")
def sensores_kit_arduino(request: Request, p: Proyecto = Depends(proyecto_accesible)):
    """Sensores y mandos del kit de Arduino UNO R4 WiFi, con su puerto, sus columnas y la biblioteca que necesitan."""
    if p.tipo != "numeros":
        raise ErrorApi(409, "solo_numeros")
    t = kits.traductor(request.query_params.get("idioma", "es")[:5])
    return {"sensores": [{"id": x.id, "nombre": t(f"kits.modulo.{x.id}"), "puerto": x.puerto, "columnas": list(x.nombres),
                          "biblioteca": x.biblioteca} for x in kit_arduino.SENSORES],
            "opciones": [{"id": o, "nombre": t(f"kits.opcion.{o}"), "biblioteca": b} for o, b in kit_arduino.OPCIONES.items()],
            "elegidos": kit_arduino.receta_de(p.columnas), "memoria": kit_arduino.MEMORIA - kit_arduino.PORTADA}


@router.get("/kits/arduino/programa")
def programa_kit_arduino(request: Request, sensores: str = "", p: Proyecto = Depends(proyecto_accesible),
                         s: Session = Depends(bd)):
    """Un .zip con el programa para registrar datos con el kit de Arduino (sensores y mandos pedidos, p. ej.
    «luz,sonido,mandos,pantalla»), la página que los recibe por el cable y la hoja de conexiones."""
    if p.tipo != "numeros":
        raise ErrorApi(409, "solo_numeros")
    idioma = request.query_params.get("idioma", "es")[:5]
    idioma = idioma if re.fullmatch(r"[a-z]{2}", idioma) else "es"
    traducir = kits.traductor(idioma)
    clases = s.scalars(select(Clase.nombre).where(Clase.proyecto_id == p.id).order_by(Clase.orden, Clase.id)).all()
    try:
        contenido = kit_arduino.paquete(*kit_arduino.leer_receta(sensores), list(clases), idioma, traducir)
    except kit_arduino.ErrorReceta as e:
        raise ErrorApi(422, e.motivo) from None
    auditoria.anotar(elemento="kit de Arduino (programa)")
    nombre = "_".join(kit_arduino.etiqueta(f"{traducir('kits.nombre')} {p.nombre}".replace(".", " ")).split()) + ".zip"
    return Response(contenido, media_type="application/zip",
                    headers={"Content-Disposition": f'attachment; filename="{nombre}"'})


@router.get("/kits/microbit")
def sensores_kit_microbit(request: Request, p: Proyecto = Depends(proyecto_accesible)):
    """Sensores de la micro:bit V2 y módulos de su kit, con sus columnas, y los pines que se reparten."""
    if p.tipo != "numeros":
        raise ErrorApi(409, "solo_numeros")
    t = kits.traductor(request.query_params.get("idioma", "es")[:5])
    return {"placa": [{"id": x.id, "columnas": list(x.columnas)} for x in kit_microbit.DE_LA_PLACA],
            "kit": [{"id": x.id, "nombre": t(f"kits.modulo.{x.id}"), "columnas": list(x.columnas), "cables": list(x.cables),
                     "analogico": x.tipo == "analogico"} for x in kit_microbit.SENSORES],
            "analogicos": list(kit_microbit.ANALOGICOS), "digitales": list(kit_microbit.DIGITALES), "memoria": kit_microbit.MEMORIA,
            "elegidos": kit_microbit.receta_de(p.columnas)}


@router.get("/kits/microbit/programa")
def programa_kit_microbit(request: Request, sensores: str = "", p: Proyecto = Depends(proyecto_accesible),
                          s: Session = Depends(bd)):
    """Un .zip con el proyecto de MakeCode para registrar datos con el kit de micro:bit (sensores pedidos, p. ej.
    «acelerometro,tierra,ldr»), la página que los recibe por el cable y la hoja de conexiones."""
    if p.tipo != "numeros":
        raise ErrorApi(409, "solo_numeros")
    idioma = request.query_params.get("idioma", "es")[:5]
    idioma = idioma if re.fullmatch(r"[a-z]{2}", idioma) else "es"
    traducir = kits.traductor(idioma)
    clases = s.scalars(select(Clase.nombre).where(Clase.proyecto_id == p.id).order_by(Clase.orden, Clase.id)).all()
    nombre = f"{traducir('kits.mb_nombre')} {p.nombre}"
    try:
        contenido = kit_microbit.paquete(*kit_microbit.leer_receta(sensores), list(clases), nombre, idioma, traducir)
    except kit_microbit.ErrorReceta as e:
        raise ErrorApi(422, e.motivo) from None
    auditoria.anotar(elemento="kit de micro:bit (programa)")
    archivo = "_".join(kit_microbit.etiqueta(nombre.replace(".", " ")).split()) + ".zip"
    return Response(contenido, media_type="application/zip",
                    headers={"Content-Disposition": f'attachment; filename="{archivo}"'})
