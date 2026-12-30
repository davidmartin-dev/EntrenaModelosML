"""Generar modelos: algoritmos disponibles, cola de trabajos y registro de modelos.

- /api/proyectos/{pid}/algoritmos, /estimar, /entrenar, /trabajos, /modelos: alumnado del
  proyecto, docente del grupo y administración.
- /api/trabajos/{id}/…: pausar, reanudar y cancelar un trabajo.
- /api/cola: la cola completa (docente: la de sus proyectos; administración: toda).
- /api/admin/modulos: módulos de algoritmos instalados, habilitarlos y probarlos.
"""

from __future__ import annotations

import logging
import shutil
from pathlib import Path

from fastapi import APIRouter, Depends, Request
from pydantic import BaseModel, Field
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from .. import cola
from ..dependencias import Actual, actual, admin, BD, docente
from ..errores import ErrorApi, no_autenticado, no_encontrado, prohibido
from ..modelos import ESTADOS_ACTIVOS, Modelo, Modulo, Proyecto, Trabajo, Usuario, ahora
from ..modulos import info_modulo, limitar_epocas, sincronizar, texto, textos_de, validar_parametros
from .. import auditoria, centros, permisos
from .clases import proyecto_accesible, proyecto_editable

router = APIRouter(prefix="/api", tags=["entrenamiento"])
registro = logging.getLogger("entrenamodelosml.entrenamiento")

HISTORIAL = 500  # la web pagina el historial


class Peticion(BaseModel):
    modulo_id: str = Field(min_length=1, max_length=64)
    parametros: dict = Field(default_factory=dict)


class CambioModelo(BaseModel):
    nombre: str | None = Field(default=None, min_length=1, max_length=80)
    notas: str | None = Field(default=None, max_length=5000)


class CambioModulo(BaseModel):
    habilitado: bool


# --- Ayudas ------------------------------------------------------------------------------

def _autor(a: Actual) -> str:
    return a.usuario.usuario if a.usuario else "alumnado"


def _algoritmo(s: Session, modulo_id: str, p: Proyecto, max_epocas: int = 0) -> tuple[Modulo, dict]:
    """Módulo habilitado en la instalación y en el centro del proyecto, para su tipo."""
    try:
        fila, manifiesto = info_modulo(s, modulo_id)
    except KeyError:
        raise ErrorApi(404, "modulo_no_disponible") from None
    if not fila.habilitado or p.tipo not in manifiesto["tipos"] or fila.id in centros.modulos_deshabilitados(p.centro):
        raise ErrorApi(404, "modulo_no_disponible")
    return fila, limitar_epocas(manifiesto, max_epocas)


def _parametros(manifiesto: dict, valores: dict) -> dict:
    try:
        return validar_parametros(manifiesto, valores)
    except ValueError as e:
        raise ErrorApi(422, "parametro_no_valido", parametro=str(e)) from None


def _ejemplos_utiles(resumen: list[dict]) -> int:
    return sum(c["ejemplos"] for c in resumen if c["ejemplos"] >= cola.MINIMO_EJEMPLOS_CLASE)


def _idioma(request: Request) -> str:
    return request.query_params.get("idioma", "es")[:5]


def _nombres_modulos(s: Session, idioma: str = "es") -> dict[str, dict]:
    nombres = {}
    for fila in s.scalars(select(Modulo)):
        try:
            _, m = info_modulo(s, fila.id)
            nombres[fila.id] = {"nombre": texto(m, "nombre", idioma, fila.id), "pausable": bool(m.get("pausable")),
                                "textos": lambda clave, m=m: texto(m, clave, idioma)}
        except KeyError:
            nombres[fila.id] = {"nombre": fila.id, "pausable": False}
    return nombres


def salida_trabajo(t: Trabajo, prev: dict[int, dict], nombres: dict[str, dict], proyecto: Proyecto | None) -> dict:
    p = prev.get(t.id, {})
    momento = ahora()
    # Segundos calculados aquí para no depender del reloj del equipo del alumnado.
    espera = max(0.0, (p["inicio"] - momento).total_seconds()) if t.estado == "en_cola" and p.get("inicio") else None
    restante = max(0.0, (p["fin"] - momento).total_seconds()) if p.get("fin") else None
    modulo = nombres.get(t.modulo_id, {"nombre": t.modulo_id, "pausable": False})
    return {
        "id": t.id, "tipo": t.tipo, "estado": t.estado, "progreso": round(t.progreso, 4), "mensaje": t.mensaje,
        "proyecto_id": t.proyecto_id, "proyecto_nombre": proyecto.nombre if proyecto else "",
        "modulo_id": t.modulo_id, "modulo_nombre": modulo["nombre"], "pausable": modulo["pausable"],
        "parametros": t.parametros, "num_ejemplos": t.num_ejemplos,
        "duracion_estimada": round(t.duracion_estimada, 1), "segundos": round(cola.segundos_ejecutados(t), 1),
        "creado": t.creado, "iniciado": t.iniciado, "terminado": t.terminado, "creado_por": t.creado_por,
        "inicio_previsto": p.get("inicio"), "fin_previsto": p.get("fin"), "posicion": p.get("posicion"),
        "segundos_espera": round(espera, 1) if espera is not None else None,
        "segundos_restantes": round(restante, 1) if restante is not None else None,
        "modelo_id": t.modelo_id,
    }


def _previsiones(request: Request, s: Session) -> dict[int, dict]:
    return cola.previsiones(s, request.app.state.config.trabajadores)


def _trabajo_permitido(s: Session, a: Actual, id_: int) -> Trabajo:
    t = s.get(Trabajo, id_)
    if t is None:
        raise no_encontrado()
    if a.usuario is None and a.proyecto is None:
        raise no_autenticado()
    if t.proyecto_id is None:
        if not permisos.es_admin(a.usuario):
            raise prohibido()  # prueba de un módulo: solo el administrador
    else:
        p = s.get(Proyecto, t.proyecto_id)
        permisos.proyecto_visible(a, p)
        auditoria.anotar_proyecto(p)
    auditoria.anotar(modulo=t.modulo_id)
    return t


def _destinos_con_exportador(request: Request, destinos, p: Proyecto | None = None) -> list[str]:
    """Solo los destinos que algún exportador instalado y habilitado (en la instalación y en el
    centro del proyecto) atiende; p. ej. ESP-DL solo si el administrador lo ha instalado."""
    from .. import exportadores

    cfg = request.app.state.config
    hay = exportadores.por_destino(cfg.datos, centros.exportadores_deshabilitados(cfg, p.centro if p else None),
                                  p.tipo if p else None)
    return [d for d in destinos or [] if d in hay]


def _con_avisos(metricas: dict | None, textos) -> dict | None:
    """Los avisos del módulo (`avisos_modulo`: clave, tipo y datos) con su texto en el idioma de quien mira,
    sacado de «aviso.<clave>» en los locales del módulo. Si el módulo ya no está, no se muestran."""
    if not metricas or not metricas.get("avisos_modulo"):
        return metricas
    salida = []
    for a in metricas["avisos_modulo"]:
        frase = textos(f"aviso.{a['clave']}") if textos else ""
        for k, v in a.get("datos", {}).items():
            frase = frase.replace("{" + k + "}", str(v))
        if frase:
            salida.append({"tipo": a.get("tipo", "aviso"), "texto": frase})
    return {**metricas, "avisos_modulo": salida}


def salida_modelo(m: Modelo, nombres: dict[str, dict], request: Request | None = None,
                  p: Proyecto | None = None) -> dict:
    return {"id": m.id, "nombre": m.nombre, "modulo_id": m.modulo_id,
            "modulo_nombre": nombres.get(m.modulo_id, {}).get("nombre", m.modulo_id),
            "modulo_version": m.modulo_version, "parametros": m.parametros, "clases": m.clases,
            "metricas": _con_avisos(m.metricas, nombres.get(m.modulo_id, {}).get("textos")),
            "destinos": _destinos_con_exportador(request, m.destinos, p) if request is not None else m.destinos, "bytes": m.bytes, "duracion": m.duracion,
            "notas": m.notas, "creado_por": m.creado_por, "creado": m.creado, "trabajo_id": m.trabajo_id}


def _modelo(s: Session, p: Proyecto, mid: int) -> Modelo:
    m = s.get(Modelo, mid)
    if m is None or m.proyecto_id != p.id:
        raise no_encontrado()
    return m


# --- Algoritmos y entrenamiento ----------------------------------------------------------

@router.get("/proyectos/{pid}/algoritmos")
def algoritmos(request: Request, p: Proyecto = Depends(proyecto_accesible), s: Session = BD):
    """Módulos habilitados para el tipo del proyecto, con su formulario de parámetros."""
    lista, idioma = [], _idioma(request)
    fuera = centros.modulos_deshabilitados(p.centro)
    for fila in s.scalars(select(Modulo).where(Modulo.habilitado.is_(True)).order_by(Modulo.id)):
        if fila.id in fuera:
            continue
        try:
            _, m = info_modulo(s, fila.id)
        except KeyError:
            continue
        if p.tipo not in m["tipos"]:
            continue
        m = limitar_epocas(m, request.app.state.config.max_epocas)
        lista.append({"id": fila.id, "version": fila.version, **textos_de(m, idioma), "nivel": m["nivel"],
                      "orden": m["orden"], "pausable": bool(m.get("pausable")),
                      "destinos": _destinos_con_exportador(request, m["destinos"], p),
                      "experimental": bool(m.get("experimental"))})
    lista.sort(key=lambda x: (x["experimental"], x["nivel"] != "principiante", x["orden"], x["nombre"]))
    resumen = cola.resumen_datos(s, p.id)
    return {"algoritmos": lista, "clases": resumen, "problema": cola.comprobar_datos(resumen),
            "minimo_por_clase": cola.MINIMO_EJEMPLOS_CLASE}


@router.get("/modulos/{id_}/saber-mas")
def saber_mas(id_: str, request: Request, a: Actual = Depends(actual), s: Session = BD):
    """Ayuda ampliada de un algoritmo (Markdown), en el idioma pedido con ?idioma=."""
    if a.usuario is None and a.proyecto is None:
        raise no_autenticado()
    try:
        _, m = info_modulo(s, id_)
    except KeyError:
        raise no_encontrado() from None
    idioma = _idioma(request)
    return {"id": id_, "nombre": texto(m, "nombre", idioma, id_), "markdown": texto(m, "saber_mas", idioma)}


@router.post("/proyectos/{pid}/estimar")
def estimar(datos: Peticion, request: Request, p: Proyecto = Depends(proyecto_accesible), s: Session = BD):
    """Duración prevista con estos parámetros y cuándo empezaría si se encolara ahora."""
    _, manifiesto = _algoritmo(s, datos.modulo_id, p, request.app.state.config.max_epocas)
    parametros = _parametros(manifiesto, datos.parametros)
    n = _ejemplos_utiles(cola.resumen_datos(s, p.id))
    segundos = cola.coste_bruto(manifiesto, n, parametros) * cola.factor_calibracion(s, datos.modulo_id)
    trabajadores = request.app.state.config.trabajadores
    espera = max(0.0, (cola.inicio_si_se_encola(s, trabajadores) - ahora()).total_seconds())
    en_cola = sum(1 for v in cola.previsiones(s, trabajadores).values() if v["posicion"])
    return {"segundos": round(segundos, 1), "espera": round(espera, 1), "ejemplos": n, "en_cola": en_cola}


@router.post("/proyectos/{pid}/entrenar", status_code=201)
def entrenar(datos: Peticion, request: Request, p: Proyecto = Depends(proyecto_editable), a: Actual = Depends(actual),
             s: Session = BD):
    auditoria.anotar(modulo=datos.modulo_id)
    fila, manifiesto = _algoritmo(s, datos.modulo_id, p, request.app.state.config.max_epocas)
    parametros = _parametros(manifiesto, datos.parametros)
    resumen = cola.resumen_datos(s, p.id)
    problema = cola.comprobar_datos(resumen)
    if problema:
        raise ErrorApi(409, problema, minimo=cola.MINIMO_EJEMPLOS_CLASE)
    if cola.trabajo_activo(s, p.id):
        raise ErrorApi(409, "ya_hay_trabajo")
    t = cola.encolar(s, request.app.state.config, p, fila.id, manifiesto, parametros, _ejemplos_utiles(resumen), _autor(a))
    s.commit()
    registro.info("%s encola un entrenamiento de %s en el proyecto %s", _autor(a), fila.id, p.nombre)
    return salida_trabajo(t, _previsiones(request, s), _nombres_modulos(s, _idioma(request)), p)


@router.get("/proyectos/{pid}/trabajos")
def trabajos_proyecto(request: Request, p: Proyecto = Depends(proyecto_accesible), s: Session = BD):
    ts = s.scalars(select(Trabajo).where(Trabajo.proyecto_id == p.id)
                   .order_by(Trabajo.id.desc()).limit(HISTORIAL)).all()
    prev, nombres = _previsiones(request, s), _nombres_modulos(s, _idioma(request))
    return [salida_trabajo(t, prev, nombres, p) for t in ts]


@router.get("/trabajos/{id_}")
def ver_trabajo(id_: int, request: Request, a: Actual = Depends(actual), s: Session = BD):
    t = _trabajo_permitido(s, a, id_)
    return salida_trabajo(t, _previsiones(request, s), _nombres_modulos(s, _idioma(request)),
                          s.get(Proyecto, t.proyecto_id) if t.proyecto_id else None)


def _accion(id_: int, request: Request, a: Actual, s: Session, accion: str) -> dict:
    t = _trabajo_permitido(s, a, id_)
    nombres = _nombres_modulos(s, _idioma(request))
    if accion == "cancelar":
        hecho = cola.cancelar(s, request.app.state.config, t)
    elif accion == "pausar":
        hecho = cola.pausar(s, t, nombres.get(t.modulo_id, {}).get("pausable", False))
    else:
        hecho = cola.reanudar(s, t)
    if not hecho:
        raise ErrorApi(409, "accion_no_posible")
    s.commit()
    registro.info("%s: %s el trabajo %d", _autor(a), accion, t.id)
    return salida_trabajo(t, _previsiones(request, s), nombres,
                          s.get(Proyecto, t.proyecto_id) if t.proyecto_id else None)


@router.post("/trabajos/{id_}/cancelar")
def cancelar(id_: int, request: Request, a: Actual = Depends(actual), s: Session = BD):
    return _accion(id_, request, a, s, "cancelar")


@router.post("/trabajos/{id_}/pausar")
def pausar(id_: int, request: Request, a: Actual = Depends(actual), s: Session = BD):
    return _accion(id_, request, a, s, "pausar")


@router.post("/trabajos/{id_}/reanudar")
def reanudar(id_: int, request: Request, a: Actual = Depends(actual), s: Session = BD):
    return _accion(id_, request, a, s, "reanudar")


@router.get("/cola")
def ver_cola(request: Request, yo: Usuario = Depends(docente), s: Session = BD):
    """Trabajos activos y los terminados en la última hora."""
    from datetime import timedelta

    hace_una_hora = ahora() - timedelta(hours=1)
    q = select(Trabajo).where((Trabajo.estado.in_(ESTADOS_ACTIVOS)) | (Trabajo.terminado > hace_una_hora))
    if not permisos.es_admin(yo):
        q = q.where(Trabajo.proyecto_id.in_(permisos.filtrar_proyectos(select(Proyecto.id), yo)))
    ts = s.scalars(q.order_by(Trabajo.id)).all()
    prev, nombres = _previsiones(request, s), _nombres_modulos(s, _idioma(request))
    proyectos = {p.id: p for p in s.scalars(select(Proyecto).where(
        Proyecto.id.in_({t.proyecto_id for t in ts if t.proyecto_id})))}
    orden = {"ejecutando": 0, "pausando": 0, "cancelando": 0, "en_cola": 1, "pausado": 2}
    ts = sorted(ts, key=lambda t: (orden.get(t.estado, 3), prev.get(t.id, {}).get("posicion") or 0,
                                   -(t.terminado.timestamp() if t.terminado else 0)))
    activos = [t for t in ts if t.estado in ESTADOS_ACTIVOS]
    return {"trabajadores": request.app.state.config.trabajadores,
            "en_marcha": sum(1 for t in activos if t.estado not in ("en_cola", "pausado")),
            "en_cola": sum(1 for t in activos if t.estado == "en_cola"),
            "trabajos": [salida_trabajo(t, prev, nombres, p) | {
                "grupo_nombre": p.grupo.nombre if p and p.grupo else "",
                "centro_nombre": p.centro.nombre if p else ""}
                for t, p in ((t, proyectos.get(t.proyecto_id)) for t in ts)]}


# --- Registro de modelos -----------------------------------------------------------------

@router.get("/proyectos/{pid}/modelos")
def listar_modelos(request: Request, p: Proyecto = Depends(proyecto_accesible), s: Session = BD):
    nombres = _nombres_modulos(s, _idioma(request))
    return [salida_modelo(m, nombres, request, p) for m in
            s.scalars(select(Modelo).where(Modelo.proyecto_id == p.id).order_by(Modelo.id.desc()))]


@router.get("/proyectos/{pid}/modelos/{mid}")
def ver_modelo(mid: int, request: Request, p: Proyecto = Depends(proyecto_accesible), s: Session = BD):
    return salida_modelo(_modelo(s, p, mid), _nombres_modulos(s, _idioma(request)), request, p)


@router.patch("/proyectos/{pid}/modelos/{mid}")
def cambiar_modelo(mid: int, datos: CambioModelo, request: Request, p: Proyecto = Depends(proyecto_editable),
                   s: Session = BD):
    m = _modelo(s, p, mid)
    auditoria.anotar(modulo=m.modulo_id, elemento=m.nombre, campos=sorted(datos.model_fields_set))
    if datos.nombre is not None:
        m.nombre = " ".join(datos.nombre.split())
    if datos.notas is not None:
        m.notas = datos.notas
    return salida_modelo(m, _nombres_modulos(s, _idioma(request)), request, p)


@router.delete("/proyectos/{pid}/modelos/{mid}", status_code=204)
def borrar_modelo(mid: int, request: Request, p: Proyecto = Depends(proyecto_editable), a: Actual = Depends(actual),
                  s: Session = BD):
    m = _modelo(s, p, mid)
    carpeta = cola.carpeta_modelo(request.app.state.config, p.id, m.id)
    auditoria.anotar(modulo=m.modulo_id, elemento=m.nombre)
    s.delete(m)
    s.commit()
    shutil.rmtree(carpeta, ignore_errors=True)
    registro.info("%s borra el modelo %d del proyecto %s", _autor(a), mid, p.nombre)


# --- Administración de módulos -----------------------------------------------------------

def _salida_modulo(s: Session, fila: Modulo, activos: dict[str, int], idioma: str = "es") -> dict:
    try:
        _, m = info_modulo(s, fila.id)
        extra = {"nombre": texto(m, "nombre", idioma, fila.id), "descripcion": texto(m, "descripcion", idioma), "tipos": m["tipos"],
                 "nivel": m["nivel"], "pausable": bool(m.get("pausable")), "destinos": m["destinos"],
                 "autor": m.get("autor", ""), "licencia": m.get("licencia", ""),
                 "experimental": bool(m.get("experimental"))}
    except KeyError:
        extra = {"nombre": fila.id, "descripcion": "", "tipos": [], "nivel": "", "pausable": False, "destinos": [],
                 "autor": "", "licencia": "", "experimental": False}
    calib = cola.factor_calibracion(s, fila.id)
    return {"id": fila.id, "version": fila.version, "integrado": fila.integrado, "habilitado": fila.habilitado,
            "prueba": fila.prueba, "prueba_mensaje": fila.prueba_mensaje, "probado": fila.probado,
            "instalado": fila.instalado, "calibracion": round(calib, 3), "trabajo_prueba": activos.get(fila.id),
            "modelos": 0, **extra}


@router.get("/admin/modulos")
def listar_modulos(request: Request, yo: Usuario = Depends(admin), s: Session = BD):
    sincronizar(s, request.app.state.config.datos)
    s.commit()
    activos = {t.modulo_id: t.id for t in s.scalars(select(Trabajo).where(
        Trabajo.tipo == "probar_modulo", Trabajo.estado.in_(ESTADOS_ACTIVOS)))}
    usos = dict(s.execute(select(Modelo.modulo_id, func.count()).group_by(Modelo.modulo_id)).all())
    salida = []
    for fila in s.scalars(select(Modulo).order_by(Modulo.integrado.desc(), Modulo.id)):
        d = _salida_modulo(s, fila, activos, _idioma(request))
        d["modelos"] = usos.get(fila.id, 0)
        salida.append(d)
    return {"modulos": salida, "carpeta": str(Path(request.app.state.config.datos) / "modulos")}


@router.patch("/admin/modulos/{id_}")
def cambiar_modulo(id_: str, datos: CambioModulo, request: Request, yo: Usuario = Depends(admin), s: Session = BD):
    fila = s.get(Modulo, id_)
    if fila is None:
        raise no_encontrado()
    auditoria.anotar(modulo=id_, tipo="modulo_habilitado" if datos.habilitado else "modulo_deshabilitado")
    if datos.habilitado and fila.prueba != "correcto" and not fila.integrado:
        raise ErrorApi(409, "modulo_sin_prueba")
    if datos.habilitado and fila.prueba == "fallido":
        raise ErrorApi(409, "modulo_sin_prueba")
    fila.habilitado = datos.habilitado
    registro.info("%s %s el módulo %s", yo.usuario, "habilita" if datos.habilitado else "deshabilita", id_)
    return _salida_modulo(s, fila, {}, _idioma(request))


@router.post("/admin/modulos/{id_}/probar", status_code=202)
def probar_modulo(id_: str, request: Request, yo: Usuario = Depends(admin), s: Session = BD):
    auditoria.anotar(modulo=id_)
    try:
        fila, manifiesto = info_modulo(s, id_)
    except KeyError:
        raise no_encontrado() from None
    if s.scalar(select(Trabajo).where(Trabajo.tipo == "probar_modulo", Trabajo.modulo_id == id_,
                                      Trabajo.estado.in_(ESTADOS_ACTIVOS))):
        raise ErrorApi(409, "ya_hay_trabajo")
    t = cola.encolar(s, request.app.state.config, None, id_, manifiesto, validar_parametros(manifiesto, {}), 24 * len(manifiesto["tipos"]),
                     yo.usuario, tipo="probar_modulo")
    t.prioridad = 10  # las pruebas son cortas y adelantan a los entrenamientos
    fila.prueba, fila.prueba_mensaje = "probando", ""
    s.commit()
    return salida_trabajo(t, _previsiones(request, s), _nombres_modulos(s, _idioma(request)), None)

