"""Sección de Descargas: llevar un modelo a TurboWarp, App Inventor, una placa, Python...

- GET /api/proyectos/{pid}/modelos/{mid}/descargas: destinos posibles para el modelo, con
  sus opciones (los que declara su algoritmo y para los que hay exportador).
- GET /api/proyectos/{pid}/modelos/{mid}/descargar/{destino}?opciones=JSON&op=...: genera
  y descarga el archivo. Muestra el avance con /api/operaciones/{op}.
- GET /api/exportadores/{id}/instrucciones?destino=...: cómo usar lo descargado (Markdown).

El modelo pasa primero al formato común («portable») en el proceso predictor, que ya tiene
TensorFlow; después el exportador lo empaqueta sin necesitarlo.
"""

from __future__ import annotations

import json
import logging
import shutil
import tempfile
from pathlib import Path

from fastapi import APIRouter, Depends, Request
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from starlette.background import BackgroundTask

from .. import auditoria, centros, cola, exportadores
from ..dependencias import Actual, actual, bd
from ..errores import ErrorApi, no_autenticado, no_encontrado
from ..exportadores.api import ErrorExportacion, Exportacion
from ..modelos import Modelo, Proyecto
from ..modulos import ErrorManifiesto, info_modulo
from ..operaciones import Avance
from ..prediccion import ErrorPrediccion
from .clases import proyecto_accesible
from .entrenamiento import _idioma, _nombres_modulos
from .pruebas import _ruta_modulo, predictor

router = APIRouter(prefix="/api", tags=["descargas"])
registro = logging.getLogger("entrenamodelosml.descargas")

MIMES = {"zip": "application/zip", "js": "text/javascript", "html": "text/html", "json": "application/json",
         "aix": "application/zip", "aia": "application/zip", "sb3": "application/zip"}


def _modelo(s: Session, p: Proyecto, mid: int) -> Modelo:
    m = s.get(Modelo, mid)
    if m is None or m.proyecto_id != p.id:
        raise no_encontrado()
    return m


def _destinos_del_algoritmo(s: Session, m: Modelo) -> list[str] | None:
    """Destinos que declara el algoritmo del modelo, o None si ya no está instalado."""
    if _ruta_modulo(s, m.modulo_id) is None:
        return None
    try:
        _, manifiesto = info_modulo(s, m.modulo_id)
    except (KeyError, ErrorManifiesto):
        return None
    return list(manifiesto["destinos"])


@router.get("/proyectos/{pid}/modelos/{mid}/descargas")
def destinos(mid: int, request: Request, p: Proyecto = Depends(proyecto_accesible), s: Session = Depends(bd)):
    m = _modelo(s, p, mid)
    del_algoritmo = _destinos_del_algoritmo(s, m)
    idioma = _idioma(request)
    lista = []
    cfg = request.app.state.config
    for destino, (man, _) in exportadores.por_destino(cfg.datos,
                                                         centros.exportadores_deshabilitados(cfg, p.centro)).items():
        if del_algoritmo is not None and destino in del_algoritmo and p.tipo in man["tipos"]:
            lista.append(exportadores.textos_de(man, destino, idioma, p.tipo))
    orden = ["turbowarp", "appinventor", "esp32s3", "esp32p4", "unor4", "micropython", "python", "html",
             "esp32s3_espnn", "esp32s31_espnn", "esp32p4_espnn", "esp32s3_espdl", "esp32s31_espdl", "esp32p4_espdl"]
    lista.sort(key=lambda d: orden.index(d["destino"]) if d["destino"] in orden else len(orden))
    return {"modelo_id": m.id, "disponible": del_algoritmo is not None, "destinos": lista}


@router.get("/exportadores/{id_}/instrucciones")
def instrucciones(id_: str, request: Request, destino: str = "", a: Actual = Depends(actual)):
    if a.usuario is None and a.proyecto is None:
        raise no_autenticado()
    carpeta = exportadores.carpetas(request.app.state.config.datos).get(id_)
    if carpeta is None:
        raise no_encontrado()
    try:
        man = exportadores.leer_manifiesto(carpeta)
    except ErrorManifiesto:
        raise no_encontrado() from None
    destino = destino if destino in man["destinos"] else man["destinos"][0]
    textos = exportadores.textos_de(man, destino, _idioma(request))
    return {"id": id_, "destino": destino, "nombre": textos["nombre"],
            "markdown": exportadores.instrucciones(man, destino, _idioma(request))}


@router.get("/proyectos/{pid}/modelos/{mid}/descargar/{destino}")
def descargar(mid: int, destino: str, request: Request, opciones: str = "{}", op: str = "",
              p: Proyecto = Depends(proyecto_accesible), s: Session = Depends(bd)):
    cfg = request.app.state.config
    m = _modelo(s, p, mid)
    auditoria.anotar(elemento=m.nombre)
    del_algoritmo = _destinos_del_algoritmo(s, m)
    if del_algoritmo is None:
        raise ErrorApi(409, "descarga_modulo_no_disponible", modelo=m.nombre)
    elegido = exportadores.por_destino(cfg.datos, centros.exportadores_deshabilitados(cfg, p.centro)).get(destino)
    if elegido is None or destino not in del_algoritmo or p.tipo not in elegido[0]["tipos"]:
        raise ErrorApi(404, "descarga_destino_no_valido")
    man, carpeta_exp = elegido
    auditoria.anotar(modulo=man["id"])
    try:
        valores = exportadores.validar_opciones(man, destino, json.loads(opciones or "{}"), p.tipo)
    except (ValueError, TypeError, AttributeError) as e:
        raise ErrorApi(422, "datos_no_validos", campo=str(e)) from None
    idioma = _idioma(request)
    ruta_modulo = _ruta_modulo(s, m.modulo_id)
    carpeta_modelo = cola.carpeta_modelo(cfg, p.id, m.id)
    nombre_modelo, nombre_proyecto = m.nombre, p.nombre
    metricas = m.metricas or {}
    validacion = {} if metricas.get("sin_validacion") else \
        {c.get("clase"): c.get("ejemplos") for c in metricas.get("por_clase") or [] if isinstance(c, dict)}
    ficha = {"proyecto": p.nombre, "modelo": m.nombre, "tipo": p.tipo,
             "algoritmo": _nombres_modulos(s, idioma).get(m.modulo_id, {}).get("nombre", m.modulo_id),
             "algoritmo_id": m.modulo_id, "algoritmo_version": m.modulo_version,
             "clases": [{"nombre": c.get("nombre"), "ejemplos": c.get("ejemplos"),
                         "validacion": validacion.get(c.get("nombre"))} for c in (m.clases or [])],
             "exactitud": metricas.get("exactitud"), "sin_validacion": bool(metricas.get("sin_validacion")),
             "creado": m.creado.strftime("%Y-%m-%d") if m.creado else ""}
    s.commit()  # la exportación puede tardar: se libera la conexión con la base de datos

    avance = Avance(cfg, op)
    base = cfg.datos / "tmp"
    base.mkdir(parents=True, exist_ok=True)
    trabajo = Path(tempfile.mkdtemp(prefix="descarga-", dir=base))
    try:
        avance(0, 3, "preparando")
        archivo = predictor(request).portable(ruta_modulo, carpeta_modelo)
        modelo = json.loads(archivo.read_text(encoding="utf-8"))
        if not exportadores.admite(man, modelo):
            raise ErrorExportacion("este tipo de modelo no se puede llevar a este destino")
        avance(1, 3, "empaquetando")
        exportador = exportadores.cargar(carpeta_exp, man)
        salida = trabajo / "salida"
        salida.mkdir()

        def informar(hechos, total, fase):
            avance(hechos, total, fase)

        e = Exportacion(modelo=modelo, carpeta_modelo=carpeta_modelo, destino=destino, nombre=nombre_proyecto,
                        opciones=valores, idioma=idioma, t=exportadores.traductor(man, idioma), salida=salida,
                        avance=informar, ficha=ficha)
        ruta = exportador.exportar(e)
        avance(3, 3, "empaquetando")
    except (ErrorExportacion, ErrorPrediccion) as error:
        shutil.rmtree(trabajo, ignore_errors=True)
        registro.warning("Proyecto %s, modelo %s, destino %s: %s", nombre_proyecto, mid, destino, error)
        raise ErrorApi(422, "descarga_fallida", mensaje=str(error)) from None
    except Exception as error:
        shutil.rmtree(trabajo, ignore_errors=True)
        registro.exception("Error al exportar el modelo %s a %s", mid, destino)
        raise ErrorApi(500, "descarga_fallida", mensaje=f"{type(error).__name__}: {error}"[:300]) from None
    finally:
        avance.terminar()
    registro.info("Proyecto %s: modelo «%s» descargado para %s", nombre_proyecto, nombre_modelo, destino)
    return FileResponse(ruta, media_type=MIMES.get(ruta.suffix.lstrip("."), "application/octet-stream"),
                        filename=ruta.name, background=BackgroundTask(shutil.rmtree, trabajo, ignore_errors=True))
