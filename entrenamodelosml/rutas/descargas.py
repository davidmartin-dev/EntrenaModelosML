"""Sección de Descargas: llevar un modelo a TurboWarp, App Inventor, una placa, Python...

- GET /api/proyectos/{pid}/modelos/{mid}/descargas: destinos posibles para el modelo, con
  sus opciones (los que declara su algoritmo y para los que hay exportador).
- GET /api/proyectos/{pid}/modelos/{mid}/descargar/{destino}?opciones=JSON&op=...: genera
  y descarga el archivo. Muestra el avance con /api/operaciones/{op}.
- GET /api/exportadores/{id}/instrucciones?destino=...: cómo usar lo descargado (Markdown).
- GET /api/proyectos/{pid}/compilaciones: comprobaciones de compilación del proyecto.
- GET /api/proyectos/{pid}/compilaciones/{id}/informe: mensajes de arduino-cli (texto).
- DELETE /api/proyectos/{pid}/compilaciones/{id}: cancela una pendiente o borra una terminada.

Con la opción «comprobar», el sketch descargado se pone además en la cola del servicio de
compilación (compilador.py), aparte del servidor web; la respuesta lo dice en la cabecera
X-Compilacion (su id) o X-Compilacion-Falta (lo que falta, en JSON).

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
from fastapi.responses import FileResponse, PlainTextResponse
from sqlalchemy.orm import Session
from starlette.background import BackgroundTask

from urllib.parse import quote

from sqlalchemy import select

from .. import cola, compilador, exportadores
from ..dependencias import Actual, actual, bd
from ..errores import ErrorApi, no_autenticado, no_encontrado
from ..exportadores.api import ErrorExportacion, Exportacion
from ..modelos import Compilacion, Modelo, Proyecto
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


def _compilar_destinos(s: Session, destinos: list[str]) -> dict:
    """Si se puede comprobar la compilación de cada destino de placa y, si no, qué falta.
    Aquí solo se mira la placa más sencilla del destino; las librerías que pide cada sketch
    se comprueban al descargarlo."""
    from ..cli import REQUISITOS_PLACAS
    estado = compilador.estado(s)
    fqbns = {"esp32s3": REQUISITOS_PLACAS["ESP32-S3"][0], "esp32p4": REQUISITOS_PLACAS["ESP32-P4"][0],
             "unor4": REQUISITOS_PLACAS["UNO R4"][0]}
    return {"activo": bool(estado.get("activo")),
            "destinos": {d: compilador.faltas(estado, {"fqbn": fqbns[d], "includes": []})
                         for d in destinos if d in fqbns}}


@router.get("/proyectos/{pid}/modelos/{mid}/descargas")
def destinos(mid: int, request: Request, p: Proyecto = Depends(proyecto_accesible), s: Session = Depends(bd)):
    m = _modelo(s, p, mid)
    del_algoritmo = _destinos_del_algoritmo(s, m)
    idioma = _idioma(request)
    lista = []
    for destino, (man, _) in exportadores.por_destino(request.app.state.config.datos).items():
        if del_algoritmo is not None and destino in del_algoritmo and p.tipo in man["tipos"]:
            lista.append(exportadores.textos_de(man, destino, idioma, p.tipo))
    orden = ["turbowarp", "appinventor", "esp32s3", "esp32p4", "unor4", "python", "html"]
    lista.sort(key=lambda d: orden.index(d["destino"]) if d["destino"] in orden else len(orden))
    return {"modelo_id": m.id, "disponible": del_algoritmo is not None, "destinos": lista,
            "compilar": _compilar_destinos(s, [d["destino"] for d in lista])}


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
    del_algoritmo = _destinos_del_algoritmo(s, m)
    if del_algoritmo is None:
        raise ErrorApi(409, "descarga_modulo_no_disponible", modelo=m.nombre)
    elegido = exportadores.por_destino(cfg.datos).get(destino)
    if elegido is None or destino not in del_algoritmo or p.tipo not in elegido[0]["tipos"]:
        raise ErrorApi(404, "descarga_destino_no_valido")
    man, carpeta_exp = elegido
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
    estado_compilador = compilador.estado(s)
    creado_por = ""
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
                        avance=informar, herramientas={"compilar": bool(estado_compilador.get("activo"))},
                        ficha=ficha)
        ruta = exportador.exportar(e)
        cabeceras = _encolar_compilacion(request, e, estado_compilador, p.id, m.id, nombre_modelo, idioma,
                                         creado_por) if e.compilacion else {}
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
                        filename=ruta.name, headers=cabeceras,
                        background=BackgroundTask(shutil.rmtree, trabajo, ignore_errors=True))


def _encolar_compilacion(request: Request, e: Exportacion, estado: dict, proyecto_id: int, modelo_id: int,
                         modelo_nombre: str, idioma: str, creado_por: str) -> dict:
    """Pone el sketch en la cola del servicio de compilación si tiene lo que necesita.
    Devuelve las cabeceras que lo cuentan al navegador."""
    cfg = request.app.state.config
    c = e.compilacion
    requisitos = compilador.requisitos_de(c["sketch"], c["fqbn"])
    falta = compilador.faltas(estado, requisitos)
    if falta:
        return {"X-Compilacion-Falta": quote(json.dumps(falta, ensure_ascii=False))}
    with request.app.state.fabrica() as s:
        if compilador.pendientes(s, proyecto_id) >= cfg.compilacion_max_por_proyecto:
            return {"X-Compilacion-Falta": quote(json.dumps([{"tipo": "limite", "nombre": str(
                cfg.compilacion_max_por_proyecto), "ayuda": ""}]))}
        nueva = compilador.encolar(s, cfg, c["sketch"], proyecto_id=proyecto_id, modelo_id=modelo_id,
                                   modelo_nombre=modelo_nombre, destino=e.destino, placa=c.get("placa", ""),
                                   fqbn=c["fqbn"], requisitos=requisitos, idioma=idioma, creado_por=creado_por)
        return {"X-Compilacion": str(nueva.id)}


def _compilacion(s: Session, p: Proyecto, cid: int) -> Compilacion:
    c = s.get(Compilacion, cid)
    if c is None or c.proyecto_id != p.id:
        raise no_encontrado()
    return c


@router.get("/proyectos/{pid}/compilaciones")
def compilaciones(p: Proyecto = Depends(proyecto_accesible), s: Session = Depends(bd)):
    posicion = compilador.posiciones(s)
    lista = s.scalars(select(Compilacion).where(Compilacion.proyecto_id == p.id)
                      .order_by(Compilacion.creado.desc(), Compilacion.id.desc()).limit(20)).all()
    estado = compilador.estado(s)
    return {"servicio_activo": bool(estado.get("activo")),
            "compilaciones": [{"id": c.id, "modelo": c.modelo_nombre, "destino": c.destino, "placa": c.placa,
                               "fqbn": c.fqbn, "estado": c.estado, "posicion": posicion.get(c.id),
                               "resumen": c.resumen, "con_informe": bool(c.informe),
                               "creado": c.creado.isoformat(),
                               "iniciado": c.iniciado.isoformat() if c.iniciado else None,
                               "terminado": c.terminado.isoformat() if c.terminado else None}
                              for c in lista]}


@router.get("/proyectos/{pid}/compilaciones/{cid}/informe")
def informe_compilacion(cid: int, p: Proyecto = Depends(proyecto_accesible), s: Session = Depends(bd)):
    c = _compilacion(s, p, cid)
    return PlainTextResponse(c.informe or "", headers={
        "Content-Disposition": f'attachment; filename="compilacion_{c.id}_{c.destino}.txt"'})


@router.delete("/proyectos/{pid}/compilaciones/{cid}")
def borrar_compilacion(cid: int, request: Request, p: Proyecto = Depends(proyecto_accesible),
                       s: Session = Depends(bd)):
    c = _compilacion(s, p, cid)
    if c.estado == "compilando":
        c.estado, c.terminado = "cancelada", None  # el servicio la detiene y borra su carpeta
        s.commit()
        return {"ok": True, "estado": "cancelada"}
    estado = c.estado
    s.delete(c)
    s.commit()
    shutil.rmtree(compilador.carpeta(request.app.state.config, cid), ignore_errors=True)
    return {"ok": True, "estado": "cancelada" if estado == "en_cola" else "borrada"}
