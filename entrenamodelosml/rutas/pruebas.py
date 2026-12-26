"""Sección de Pruebas: probar los modelos del proyecto con entradas nuevas.

- GET  /api/proyectos/{pid}/pruebas: modelos que se pueden probar y límites.
- POST /api/proyectos/{pid}/probar: prueba uno o dos modelos con las mismas entradas
  (archivos, fotos de la cámara, grabaciones del micrófono o texto escrito).

Las entradas se normalizan igual que los ejemplos de entrenamiento (medios.py), se
guardan en una carpeta temporal mientras se usan y se borran al terminar: probar no
añade nada al proyecto.

En los proyectos de números, un CSV con una columna «clase» (como el registro de una micro:bit)
dice qué es cada fila: la respuesta lleva también los aciertos de cada modelo (`aciertos`).
"""

from __future__ import annotations

import logging
import os
import shutil
import tempfile
from pathlib import Path

from fastapi import APIRouter, Depends, File, Form, Request, UploadFile
from sqlalchemy import select
from sqlalchemy.orm import Session

from .. import auditoria, cola, medios, microbit
from ..dependencias import bd
from ..errores import ErrorApi
from ..modelos import Modelo, Modulo, Proyecto
from ..prediccion import ErrorPrediccion, Predictor
from .clases import proyecto_accesible
from .entrenamiento import _idioma, _nombres_modulos

router = APIRouter(prefix="/api/proyectos/{pid}", tags=["pruebas"])
registro = logging.getLogger("entrenamodelosml.pruebas")

MAX_MODELOS = 2
MAX_FILAS_CON_CLASE = 500    # son números: probar muchas cuesta poco


def predictor(request: Request) -> Predictor:
    app = request.app
    if getattr(app.state, "predictor", None) is None:
        cfg = app.state.config
        app.state.predictor = Predictor(cfg, inactividad=cfg.pruebas_inactividad_minutos * 60)
    return app.state.predictor


def _ruta_modulo(s: Session, modulo_id: str) -> Path | None:
    """Carpeta del módulo si está instalado y se puede usar (aunque esté deshabilitado para entrenar)."""
    fila = s.get(Modulo, modulo_id)
    if fila is None or not fila.ruta or not (Path(fila.ruta) / "modulo.py").exists():
        return None
    if fila.prueba == "fallido" and fila.prueba_mensaje.startswith("faltan los paquetes"):
        return None
    return Path(fila.ruta)


def _aciertos(modelos: list[dict], resultados: list[dict]) -> dict | None:
    """Cuenta los aciertos por clase de las filas que traían la suya, y anota en cada predicción si acierta."""
    con_clase = [r for r in resultados if "esperada" in r["entrada"]]
    if not con_clase:
        return None
    # La placa escribe los nombres sin tildes ni signos, como al importar.
    indices = [{**{e.casefold(): i for i, e in enumerate(microbit.etiquetas(m["clases"]))},
                **{c.casefold(): i for i, c in enumerate(m["clases"])}} for m in modelos]
    por_clase: dict[str, dict] = {}
    for r in con_clase:
        esperada = r["entrada"]["esperada"]
        for m, indice in zip(modelos, indices):
            if esperada.casefold() in indice:
                esperada = r["entrada"]["esperada"] = m["clases"][indice[esperada.casefold()]]
                break
        c = por_clase.setdefault(esperada, {"clase": esperada, "total": 0, "aciertos": [0] * len(modelos)})
        c["total"] += 1
        for k, (p, indice) in enumerate(zip(r["predicciones"], indices)):
            p["acierto"] = p["clase"] is not None and p["clase"] == indice.get(esperada.casefold())
            c["aciertos"][k] += p["acierto"]
    clases = list(por_clase.values())
    return {"total": len(con_clase), "aciertos": [sum(c["aciertos"][k] for c in clases) for k in range(len(modelos))],
            "por_clase": clases}


def _salida(m: Modelo, nombres: dict, disponible: bool) -> dict:
    return {"id": m.id, "nombre": m.nombre, "modulo_id": m.modulo_id,
            "modulo_nombre": nombres.get(m.modulo_id, {}).get("nombre", m.modulo_id),
            "clases": [c["nombre"] for c in m.clases], "exactitud": (m.metricas or {}).get("exactitud"),
            "creado": m.creado, "disponible": disponible}


@router.get("/pruebas")
def modelos_para_probar(request: Request, p: Proyecto = Depends(proyecto_accesible), s: Session = Depends(bd)):
    cfg = request.app.state.config
    nombres = _nombres_modulos(s, _idioma(request))
    modelos = s.scalars(select(Modelo).where(Modelo.proyecto_id == p.id).order_by(Modelo.id.desc())).all()
    return {"modelos": [_salida(m, nombres, _ruta_modulo(s, m.modulo_id) is not None) for m in modelos],
            "max_entradas": cfg.pruebas_max_entradas, "max_modelos": MAX_MODELOS,
            "extensiones": sorted(medios.EXTENSIONES[p.tipo]), "max_archivo": cfg.max_archivo_mb * 1024 * 1024, "columnas": p.columnas}


def _ids(texto: str) -> list[int]:
    try:
        ids = [int(x) for x in texto.replace(" ", "").split(",") if x]
    except ValueError:
        raise ErrorApi(422, "datos_no_validos", campo="modelos") from None
    ids = list(dict.fromkeys(ids))
    if not 1 <= len(ids) <= MAX_MODELOS:
        raise ErrorApi(422, "pruebas_numero_modelos", maximo=MAX_MODELOS)
    return ids


@router.post("/probar")
def probar(request: Request, modelos: str = Form(...), texto: str = Form(""),
           archivos: list[UploadFile] = File(default=[]), p: Proyecto = Depends(proyecto_accesible),
           s: Session = Depends(bd)):
    cfg = request.app.state.config
    elegidos = []
    for mid in _ids(modelos):
        m = s.get(Modelo, mid)
        if m is None or m.proyecto_id != p.id:
            raise ErrorApi(404, "no_encontrado")
        ruta = _ruta_modulo(s, m.modulo_id)
        if ruta is None:
            raise ErrorApi(409, "pruebas_modulo_no_disponible", modelo=m.nombre)
        elegidos.append((m, ruta))
    auditoria.anotar(modulo=", ".join(dict.fromkeys(m.modulo_id for m, _ in elegidos)),
                     elemento=", ".join(m.nombre for m, _ in elegidos))

    # 1. Entradas: [(descripción, valor)], donde valor es el texto (str) o el nombre del archivo temporal.
    limite = cfg.max_archivo_mb * 1024 * 1024
    descripciones: list[dict] = []
    valores: list = []
    rechazadas: list[dict] = []
    temporales: list[tuple[str, bytes]] = []
    recortadas = False

    def anadir(descripcion: dict, valor) -> bool:
        nonlocal recortadas
        if len(valores) >= (MAX_FILAS_CON_CLASE if "esperada" in descripcion else cfg.pruebas_max_entradas):
            recortadas = True
            return False
        descripciones.append(descripcion)
        valores.append(valor)
        return True

    dimension = len(p.columnas or [])

    def filas(texto_filas: str, nombre: str | None, archivo: int | None) -> None:
        texto_filas = texto_filas[:200_000]
        r = medios.separar_por_clase(texto_filas, p.columnas)
        if r is None:
            r = medios.normalizar_filas(texto_filas)
            entradas = [(n, {}) for n in r.filas]
        else:
            entradas = [(n, {"esperada": c}) for c, lista in r.por_clase.items() for n in lista]
        for linea, motivo in r.rechazadas:
            rechazadas.append({"nombre": linea, "error": f"error.{motivo}"})
        for n, esperada in entradas:
            if dimension and len(n.valores) != dimension:
                rechazadas.append({"nombre": n.texto[:40], "error": "error.columnas_distintas"})
                continue
            if not anadir({"texto": n.texto, "nombre": nombre, "archivo": archivo, "fragmento": None, **esperada}, n.valores):
                break

    if texto.strip():
        if p.tipo == "numeros":
            filas(texto, None, None)
        elif p.tipo != "texto":
            raise ErrorApi(409, "solo_texto")
        else:
            for frase in medios.normalizar_frases(texto[:200_000]):
                if not anadir({"texto": frase.texto, "archivo": None, "fragmento": None}, frase.texto):
                    break
    for i, a in enumerate(archivos):
        nombre = a.filename or "archivo"
        contenido = a.file.read(limite + 1)
        if len(contenido) > limite:
            rechazadas.append({"nombre": nombre, "error": "error.archivo_demasiado_grande"})
            continue
        try:
            if p.tipo == "numeros":
                if os.path.splitext(nombre)[1].lower() not in medios.EXT_NUMEROS:
                    raise medios.ErrorMedio("tipo_de_archivo")
                filas(medios.decodificar_texto(contenido), nombre, i)
                continue
            partes = medios.normalizar(p.tipo, nombre, contenido)
        except medios.ErrorMedio as e:
            rechazadas.append({"nombre": nombre, "error": f"error.{e.motivo}"})
            continue
        for j, n in enumerate(partes):
            fragmento = j if p.tipo == "audio" and len(partes) > 1 else None
            if p.tipo == "texto":
                ok = anadir({"texto": n.texto, "nombre": nombre, "archivo": i, "fragmento": None}, n.texto)
            else:
                temporales.append((f"{len(valores)}{n.extension}", n.contenido))
                ok = anadir({"nombre": nombre, "archivo": i, "fragmento": fragmento}, temporales[-1][0])
            if not ok:
                break
    if not valores:
        raise ErrorApi(422, "pruebas_sin_entradas", rechazadas=rechazadas)

    # 2. Predicción con cada modelo, en la carpeta temporal.
    base = cfg.datos / "tmp"
    base.mkdir(parents=True, exist_ok=True)
    carpeta = Path(tempfile.mkdtemp(prefix="pruebas-", dir=base))
    try:
        for nombre, contenido in temporales:
            (carpeta / nombre).write_bytes(contenido)
        entradas = [v if p.tipo in ("texto", "numeros") else carpeta / v for v in valores]
        nombres = _nombres_modulos(s, _idioma(request))
        salida_modelos, predicciones = [], []
        for m, ruta in elegidos:
            info = _salida(m, nombres, True)
            try:
                probabilidades, segundos = predictor(request).predecir(
                    ruta, cola.carpeta_modelo(cfg, p.id, m.id), entradas)
                if len(probabilidades) != len(entradas):
                    raise ErrorPrediccion("el módulo no ha devuelto una predicción por entrada")
                info["milisegundos"] = round(segundos * 1000 / len(entradas), 1)
                predicciones.append(probabilidades)
            except ErrorPrediccion as e:
                registro.warning("Proyecto %s, modelo %s: %s", p.nombre, m.id, e.mensaje)
                info["error"] = e.mensaje
                predicciones.append(None)
            salida_modelos.append(info)
    finally:
        shutil.rmtree(carpeta, ignore_errors=True)

    resultados = []
    for k, d in enumerate(descripciones):
        filas = []
        for info, prob in zip(salida_modelos, predicciones):
            if prob is None:
                filas.append({"modelo_id": info["id"], "probabilidades": None, "clase": None})
                continue
            fila = prob[k]
            filas.append({"modelo_id": info["id"], "probabilidades": fila,
                          "clase": max(range(len(fila)), key=fila.__getitem__) if fila else None})
        resultados.append({"entrada": d, "predicciones": filas})
    return {"modelos": salida_modelos, "resultados": resultados, "aciertos": _aciertos(salida_modelos, resultados),
            "rechazadas": rechazadas, "recortadas": recortadas}
