"""Gráficos de los modelos, en SVG (ADR 0027). Se dibujan cuando se piden y se guardan en la carpeta del modelo.

- GET  /api/proyectos/{pid}/modelos/{mid}/graficos: dibujos que admite el modelo y sus opciones.
- GET  /api/proyectos/{pid}/modelos/{mid}/graficos/{tipo}.svg?opciones: el dibujo.
- POST /api/proyectos/{pid}/modelos/{mid}/recorrido: por dónde pasa una fila en los dibujos de un modelo de números.
- POST /api/proyectos/{pid}/modelos/{mid}/explicar: qué parte de una frase, un sonido o una foto decide.

Lo que envía el alumnado para explicarlo no se guarda, ni tampoco su dibujo.
"""

from __future__ import annotations

import hashlib
import io
import json
import logging
import shutil
import tempfile
from pathlib import Path

import numpy as np
from fastapi import APIRouter, Depends, File, Form, Request, Response, UploadFile
from PIL import Image
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from .. import auditoria, cola, medios
from ..dependencias import bd
from ..ejemplos import ruta_muestra
from ..errores import ErrorApi, no_encontrado
from ..exportadores.motor.motor import Modelo as Motor
from ..exportadores.motor.motor import _leer_audio
from ..graficos import Textos, cache, esquema, numeros, otros
from ..modelos import Clase, Modelo, Muestra, Proyecto
from ..prediccion import ErrorPrediccion
from .clases import proyecto_accesible
from .descargas import _modelo
from .entrenamiento import _idioma
from .pruebas import _ruta_modulo, predictor

router = APIRouter(prefix="/api/proyectos/{pid}/modelos/{mid}", tags=["gráficos"])
registro = logging.getLogger("entrenamodelosml.graficos")

MAX_FILAS = 2000
MAX_GRABACIONES = 30   # por clase, para el sonido medio
CABECERAS = {"Content-Security-Policy": "default-src 'none'; style-src 'unsafe-inline'; sandbox", "Cache-Control": "private, no-cache"}


def _abrir(request: Request, s: Session, p: Proyecto, m: Modelo) -> dict:
    """El modelo portable (lo prepara el proceso predictor si aún no existe)."""
    ruta = _ruta_modulo(s, m.modulo_id)
    if ruta is None:
        raise ErrorApi(409, "pruebas_modulo_no_disponible", modelo=m.nombre)
    try:
        archivo = predictor(request).portable(ruta, cola.carpeta_modelo(request.app.state.config, p.id, m.id))
        return json.loads(archivo.read_text(encoding="utf-8"))
    except (ErrorPrediccion, OSError, ValueError) as e:
        registro.warning("Proyecto %s, modelo %s: no se puede dibujar: %s", p.nombre, m.id, e)
        raise ErrorApi(409, "grafico_no_disponible") from None


def _muestras(s: Session, p: Proyecto, m: Modelo) -> list[tuple[int, Muestra]]:
    """Ejemplos del proyecto que ya estaban al entrenar, con el número de su clase en el modelo.

    El modelo no guarda con qué ejemplos aprendió: los borrados o cambiados de clase después no se pueden recuperar.
    """
    indice = {c["nombre"]: i for i, c in enumerate(m.clases or [])}
    consulta = select(Muestra, Clase.nombre).join(Clase, Muestra.clase_id == Clase.id).where(
        Muestra.proyecto_id == p.id, Muestra.en_papelera.is_(False), Muestra.creada <= m.creado).order_by(Muestra.id)
    return [(indice[nombre], x) for x, nombre in s.execute(consulta) if nombre in indice]


def _filas(s: Session, p: Proyecto, m: Modelo, dimension: int) -> tuple[numeros.Datos, str]:
    """Filas para pintar como puntos y su huella, que forma parte de la clave de los dibujos guardados."""
    filas, etiquetas = [], []
    for k, x in _muestras(s, p, m):
        try:
            fila = [float(v) for v in (x.texto or "").split(",")]
        except ValueError:
            continue
        if len(fila) == dimension:
            filas.append(fila)
            etiquetas.append(k)
    if len(filas) > MAX_FILAS:
        elegidas = np.linspace(0, len(filas) - 1, MAX_FILAS).astype(int)
        filas, etiquetas = [filas[i] for i in elegidas], [etiquetas[i] for i in elegidas]
    X, y = np.asarray(filas, dtype=np.float64).reshape(-1, dimension), np.asarray(etiquetas, dtype=int)
    return numeros.Datos(X, y), hashlib.sha256(X.tobytes() + y.tobytes()).hexdigest()


def _numeros(portable: dict) -> numeros.ModeloNumeros:
    if portable.get("rasgos", {}).get("tipo") != "vector":
        raise ErrorApi(409, "grafico_no_disponible")
    return numeros.ModeloNumeros(portable)


def _leer_fila(valores: str, dimension: int) -> list[float]:
    try:
        fila = [float(v) for v in valores.split(",")]
    except ValueError:
        fila = []
    if len(fila) != dimension or not all(np.isfinite(fila)):
        raise ErrorApi(422, "columnas_distintas")
    return fila


@router.get("/graficos")
def graficos(mid: int, request: Request, p: Proyecto = Depends(proyecto_accesible), s: Session = Depends(bd)):
    """Todos los modelos tienen al menos el dibujo de cómo están hechos («esquema»)."""
    m = _modelo(s, p, mid)
    try:
        r = _propios(request, s, p, m)
    except ErrorApi:   # sin modelo portable: queda el modelo teórico
        r = {"tipos": []}
    r["tipos"].append("esquema")
    return r


def _propios(request: Request, s: Session, p: Proyecto, m: Modelo) -> dict:
    """Los dibujos que dependen del tipo de proyecto y del algoritmo."""
    if p.tipo == "audio":
        return {"tipos": ["sonidos"] if _muestras(s, p, m) else []}
    if p.tipo == "texto":
        return {"tipos": ["palabras"] if otros.palabras_de_clases(Motor(_abrir(request, s, p, m))) else []}
    if p.tipo != "numeros":
        return {"tipos": []}
    modelo = _numeros(_abrir(request, s, p, m))
    datos, _ = _filas(s, p, m, len(modelo.columnas))
    r = {"tipos": numeros.disponibles(modelo), "columnas": modelo.columnas, "clases": modelo.clases}
    if "mapa" in r["tipos"]:
        r["ejes"] = [modelo.columnas[i] for i in numeros.elegir_ejes(modelo, datos)]
    if modelo.arboles:
        r["arboles"] = len(modelo.arboles)
        r["profundidad"] = max(numeros._profundidad(a) for a in modelo.arboles)
        r["niveles"] = {"valores": list(numeros.NIVELES), "defecto": numeros.NIVELES_DEFECTO}
    # Una fila de ejemplo de cada clase, para probar el recorrido sin escribir números.
    r["ejemplos"] = [{"clase": modelo.clases[k], "valores": datos.filas[np.flatnonzero(datos.etiquetas == k)[0]].tolist()}
                     for k in np.unique(datos.etiquetas)]
    return r


@router.get("/graficos/{tipo}.svg")
def dibujo(mid: int, tipo: str, request: Request, x: str = "", y: str = "", niveles: int = numeros.NIVELES_DEFECTO, arbol: int = 0,
           detalle: bool = False, fila: str = "", p: Proyecto = Depends(proyecto_accesible), s: Session = Depends(bd)):
    m = _modelo(s, p, mid)
    t = Textos(_idioma(request))
    carpeta = cola.carpeta_modelo(request.app.state.config, p.id, m.id)
    if tipo == "sonidos" and p.tipo == "audio":
        elegidas = _grabaciones(s, p, m)
        opciones = {"muestras": {k: [x.id for x in lista] for k, lista in elegidas.items()}, "nombres": m.clases}
        return _svg(request, carpeta, tipo, {**opciones, "idioma": t.idioma}, lambda: _sonido_medio(request, m, elegidas, t))
    if tipo == "esquema":
        d = _descripcion(request, s, p, m)
        return _svg(request, carpeta, tipo, {"idioma": t.idioma, "teorico": d.teorico}, lambda: esquema.esquema(d, t))
    portable = _abrir(request, s, p, m)
    if tipo == "palabras":
        motor = Motor(portable)
        if not otros.palabras_de_clases(motor):
            raise no_encontrado()
        return _svg(request, carpeta, tipo, {"idioma": t.idioma}, lambda: otros.palabras(motor, t))
    modelo = _numeros(portable)
    tipos = numeros.disponibles(modelo)
    if tipo not in tipos and not (tipo == "arbol" and "bosque" in tipos):
        raise no_encontrado()
    datos, huella = _filas(s, p, m, len(modelo.columnas))
    opciones = {"idioma": t.idioma, "filas": huella}
    if tipo == "arbol":
        niveles = min(max(niveles, numeros.NIVELES[0]), numeros.NIVELES[-1])
        numero = min(max(arbol, 0), len(modelo.arboles) - 1)
        opciones |= {"niveles": niveles, "arbol": numero, "detalle": detalle}
        return _svg(request, carpeta, tipo, opciones, lambda: numeros.arbol(modelo, datos, t, niveles, numero, detalle))
    if tipo == "bosque":
        return _svg(request, carpeta, tipo, opciones, lambda: numeros.bosque(modelo, datos, t))
    if tipo == "red":
        return _svg(request, carpeta, tipo, opciones | {"detalle": detalle}, lambda: numeros.red(modelo, datos, t, detalle))
    if fila:   # el mapa de una fila probada es de quien la prueba: no se guarda
        valores = _leer_fila(fila, len(modelo.columnas))
        return Response(numeros.mapa(modelo, datos, t, x, y, valores), media_type="image/svg+xml", headers=CABECERAS)
    ejes = numeros.elegir_ejes(modelo, datos, x, y)
    return _svg(request, carpeta, tipo, opciones | {"ejes": ejes},
                lambda: numeros.mapa(modelo, datos, t, *(modelo.columnas[i] for i in ejes)))


def _descripcion(request: Request, s: Session, p: Proyecto, m: Modelo) -> esquema.Descripcion:
    try:
        return esquema.describir(_abrir(request, s, p, m))
    except ErrorApi:
        pass
    except (KeyError, IndexError, TypeError, ValueError) as e:   # un módulo de terceros con otro formato
        registro.warning("Proyecto %s, modelo %s: descripción no reconocida: %r", p.nombre, m.id, e)
    return esquema.teorico(p.tipo, [c["nombre"] for c in m.clases or []], m.modulo_id)


def _svg(request: Request, carpeta: Path, tipo: str, opciones: dict, dibujar) -> Response:
    # El navegador guarda el dibujo y pregunta con su etiqueta si sigue valiendo.
    etiqueta = f'"{cache.clave(tipo, opciones)}"'
    if request.headers.get("if-none-match") == etiqueta:
        return Response(status_code=304, headers={**CABECERAS, "ETag": etiqueta})
    contenido, _, guardado = cache.obtener(carpeta, tipo, opciones, dibujar)
    return Response(contenido, media_type="image/svg+xml",
                    headers={**CABECERAS, "ETag": etiqueta, "X-Grafico-Guardado": "si" if guardado else "no"})


def _grabaciones(s: Session, p: Proyecto, m: Modelo) -> dict[int, list[Muestra]]:
    por_clase: dict[int, list[Muestra]] = {}
    for k, x in _muestras(s, p, m):
        por_clase.setdefault(k, []).append(x)
    if not por_clase:
        raise no_encontrado()
    return {k: [lista[i] for i in np.unique(np.linspace(0, len(lista) - 1, MAX_GRABACIONES).astype(int))]
            for k, lista in sorted(por_clase.items())}


def _sonido_medio(request: Request, m: Modelo, elegidas: dict[int, list[Muestra]], t: Textos) -> str:
    cfg, medias = request.app.state.config, []
    for k, lista in elegidas.items():
        sonidos = []
        for x in lista:
            try:
                sonidos.append(_leer_audio(ruta_muestra(cfg, x)))
            except (OSError, ValueError, EOFError):
                continue
        if sonidos:
            medias.append((k, m.clases[k]["nombre"], len(sonidos), otros.media_sonidos(sonidos)))
    if not medias:
        raise no_encontrado()
    return otros.sonidos(medias, t)


class Fila(BaseModel):
    valores: list[float] = Field(max_length=1000)


@router.post("/recorrido")
def recorrido(mid: int, datos: Fila, request: Request, p: Proyecto = Depends(proyecto_accesible), s: Session = Depends(bd)):
    modelo = _numeros(_abrir(request, s, p, _modelo(s, p, mid)))
    return numeros.recorrido(modelo, _leer_fila(",".join(map(str, datos.valores)), len(modelo.columnas)))


@router.post("/explicar")
def explicar(mid: int, request: Request, texto: str = Form(""), fragmento: int = Form(0), archivo: UploadFile | None = File(None),
             p: Proyecto = Depends(proyecto_accesible), s: Session = Depends(bd)):
    cfg = request.app.state.config
    m = _modelo(s, p, mid)
    auditoria.anotar(modulo=m.modulo_id, elemento=m.nombre)
    ruta = _ruta_modulo(s, m.modulo_id)
    if ruta is None:
        raise ErrorApi(409, "pruebas_modulo_no_disponible", modelo=m.nombre)
    if p.tipo == "numeros":
        raise ErrorApi(409, "grafico_no_disponible")
    t = Textos(_idioma(request))
    clases = [c["nombre"] for c in m.clases]
    carpeta_modelo = cola.carpeta_modelo(cfg, p.id, m.id)

    def predecir(entradas: list) -> list[list[float]]:
        return predictor(request).predecir(ruta, carpeta_modelo, entradas)[0]

    contenido = None
    if p.tipo != "texto":
        limite = cfg.max_archivo_mb * 1024 * 1024
        contenido = archivo.file.read(limite + 1) if archivo else b""
        if len(contenido) > limite:
            raise ErrorApi(413, "archivo_demasiado_grande")
    base = cfg.datos / "tmp"
    base.mkdir(parents=True, exist_ok=True)
    s.commit()   # el modelo se pregunta muchas veces: se libera la conexión con la base de datos
    carpeta = Path(tempfile.mkdtemp(prefix="explicar-", dir=base))
    try:
        if p.tipo == "texto":
            frases = medios.normalizar_frases(texto[:20_000])
            if not frases:
                raise ErrorApi(422, "pruebas_sin_entradas")
            return otros.explicar_texto(frases[0].texto, clases, predecir, t)
        try:
            partes = medios.normalizar(p.tipo, archivo.filename or "archivo", contenido) if contenido else []
        except medios.ErrorMedio as e:
            raise ErrorApi(422, e.motivo) from None
        if not 0 <= fragmento < len(partes):
            raise ErrorApi(422, "pruebas_sin_entradas")
        parte = partes[fragmento].contenido
        if p.tipo == "audio":
            original = carpeta / "original.wav"
            original.write_bytes(parte)
            return otros.explicar_sonido(_leer_audio(original), clases, lambda v: predecir(_en_archivos(carpeta, v, _wav, ".wav")), t)
        with Image.open(io.BytesIO(parte)) as img:
            return otros.explicar_imagen(img, clases, lambda v: predecir(_en_archivos(carpeta, v, _png, ".png")), t)
    except ErrorPrediccion as e:
        registro.warning("Proyecto %s, modelo %s: no se puede explicar: %s", p.nombre, m.id, e.mensaje)
        raise ErrorApi(409, "grafico_no_disponible") from None
    finally:
        shutil.rmtree(carpeta, ignore_errors=True)


def _en_archivos(carpeta: Path, entradas: list, escribir, extension: str) -> list[Path]:
    rutas = []
    for i, e in enumerate(entradas):
        rutas.append(carpeta / f"{i}{extension}")
        escribir(rutas[-1], e)
    return rutas


def _wav(ruta: Path, x: np.ndarray) -> None:
    import wave

    with wave.open(str(ruta), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(otros.FS)
        w.writeframes((np.clip(x, -1, 1) * 32767).astype("<i2").tobytes())


def _png(ruta: Path, img: Image.Image) -> None:
    img.save(ruta, compress_level=1)
