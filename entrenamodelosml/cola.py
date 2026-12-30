"""Cola de trabajos guardada en la base de datos y trabajadores que la atienden (ADR 0001).

Estados de un trabajo::

    en_cola → ejecutando → terminado | fallido
                  │  ↘ cancelando → cancelado
                  ↘ pausando → pausado → (reanudar) en_cola
    en_cola → pausado | cancelado

- Un proyecto solo puede tener un trabajo activo (en cola, en marcha o en pausa), así que
  un trabajador puede reclamar cualquier trabajo en cola sin chocar con otro.
- Cada trabajo se ejecuta en un proceso hijo. Si no atiende una cancelación en
  `espera_cancelacion` segundos, el supervisor lo mata.
- La estimación usa la fórmula de coste del módulo corregida por un factor de calibración
  (media móvil del cociente duración real / estimada).
- Un trabajo «en marcha» sin latido durante `LATIDO_PERDIDO` segundos (el servidor se
  reinició, por ejemplo) vuelve a la cola; si tenía un punto de control, sigue desde él.
"""

from __future__ import annotations

import json
import logging
import multiprocessing as mp
import os
import re
import shutil
import socket
import tempfile
import time
import traceback
from datetime import datetime, timedelta
from pathlib import Path

from sqlalchemy import func, select, update
from sqlalchemy.orm import Session

from . import auditoria
from .almacen import carpeta_proyecto
from .config import Config
from .db import crear_motor, fabrica_sesiones
from .ejemplos import ruta_muestra
from .modelos import (ESTADOS_ACTIVOS, ESTADOS_EN_MARCHA, Calibracion, Clase, Modelo, Modulo, Muestra, Proyecto,
                      Trabajo, ahora)
from .modulos import cargar_algoritmo, coste_bruto, info_modulo, sincronizar
from .modulos.api import PAUSADO, Cancelado, Control, Datos, ErrorModulo

registro = logging.getLogger("entrenamodelosml.cola")

LATIDO_PERDIDO = 90  # segundos
INTERVALO_INFORME = 0.5  # segundos entre escrituras de progreso
ALFA_CALIBRACION = 0.3
MINIMO_EJEMPLOS_CLASE = 2


# --- Carpetas ----------------------------------------------------------------------------

def carpeta_trabajo(cfg: Config, trabajo_id: int) -> Path:
    return Path(cfg.datos) / "trabajos" / str(int(trabajo_id))


def carpeta_cache(cfg: Config, proyecto_id: int) -> Path:
    """Rasgos ya calculados de los ejemplos (embeddings...). Se puede borrar sin perder nada."""
    return carpeta_proyecto(cfg.datos, proyecto_id) / "cache"


def carpeta_modelo(cfg: Config, proyecto_id: int, modelo_id: int) -> Path:
    return carpeta_proyecto(cfg.datos, proyecto_id) / "modelos" / str(int(modelo_id))


# --- Estimación --------------------------------------------------------------------------

def factor_calibracion(s: Session, modulo_id: str) -> float:
    c = s.get(Calibracion, modulo_id)
    return c.factor if c else 1.0


def _calibrar(s: Session, modulo_id: str, bruta: float, real: float) -> None:
    cociente = max(0.05, min(20.0, real / max(bruta, 1e-6)))
    c = s.get(Calibracion, modulo_id)
    if c is None:
        s.add(Calibracion(modulo_id=modulo_id, factor=cociente, muestras=1))
    else:
        c.factor = (1 - ALFA_CALIBRACION) * c.factor + ALFA_CALIBRACION * cociente
        c.muestras += 1


def segundos_ejecutados(t: Trabajo, momento: datetime | None = None) -> float:
    tramo = ((momento or ahora()) - t.tramo_iniciado).total_seconds() if t.tramo_iniciado else 0.0
    return t.segundos_previos + max(0.0, tramo)


def previsiones(s: Session, trabajadores: int, momento: datetime | None = None) -> dict[int, dict]:
    """Simula el reparto de la cola entre los trabajadores.

    Devuelve {id: {"inicio", "fin", "posicion"}} para los trabajos en marcha y en cola.
    """
    return _simular(s, trabajadores, momento or ahora())[0]


def inicio_si_se_encola(s: Session, trabajadores: int) -> datetime:
    """Cuándo empezaría un trabajo nuevo que se pusiera ahora al final de la cola."""
    return min(_simular(s, trabajadores, ahora())[1])


def _simular(s: Session, trabajadores: int, momento: datetime) -> tuple[dict[int, dict], list[datetime]]:
    en_marcha = s.scalars(select(Trabajo).where(Trabajo.estado.in_(ESTADOS_EN_MARCHA))).all()
    en_cola = s.scalars(select(Trabajo).where(Trabajo.estado == "en_cola")
                        .order_by(Trabajo.prioridad.desc(), Trabajo.creado, Trabajo.id)).all()
    libres: list[datetime] = []
    resultado: dict[int, dict] = {}
    for t in en_marcha:
        restante = max(0.0, t.duracion_estimada - segundos_ejecutados(t, momento))
        if t.progreso > 0.05:  # con progreso real, se ajusta al ritmo observado
            ritmo = segundos_ejecutados(t, momento) / t.progreso
            restante = max(0.0, ritmo * (1 - t.progreso))
        fin = momento + timedelta(seconds=restante)
        libres.append(fin)
        resultado[t.id] = {"inicio": t.iniciado, "fin": fin, "posicion": 0}
    libres += [momento] * max(0, trabajadores - len(libres))
    for posicion, t in enumerate(en_cola, start=1):
        libres.sort()
        inicio = libres[0]
        restante = max(0.5, t.duracion_estimada * (1 - t.progreso))
        fin = inicio + timedelta(seconds=restante)
        libres[0] = fin
        resultado[t.id] = {"inicio": inicio, "fin": fin, "posicion": posicion}
    return resultado, libres


# --- Datos de un proyecto ----------------------------------------------------------------

def resumen_datos(s: Session, proyecto_id: int) -> list[dict]:
    """Clases (en su orden) con el número de ejemplos fuera de la papelera."""
    cuentas = dict(s.execute(select(Muestra.clase_id, func.count()).where(
        Muestra.proyecto_id == proyecto_id, Muestra.en_papelera.is_(False)).group_by(Muestra.clase_id)).all())
    clases = s.scalars(select(Clase).where(Clase.proyecto_id == proyecto_id).order_by(Clase.orden, Clase.id))
    return [{"id": c.id, "nombre": c.nombre, "ejemplos": cuentas.get(c.id, 0)} for c in clases]


def comprobar_datos(resumen: list[dict]) -> str | None:
    """Clave de error si los datos no bastan para entrenar, o None."""
    utiles = [c for c in resumen if c["ejemplos"] >= MINIMO_EJEMPLOS_CLASE]
    if len(utiles) < 2:
        return "faltan_datos"
    return None


def _instantanea(s: Session, cfg: Config, t: Trabajo, p: Proyecto) -> dict:
    """Lista de ejemplos al empezar el trabajo. Se guarda para que una reanudación use los mismos."""
    clases = [c for c in resumen_datos(s, p.id) if c["ejemplos"] >= MINIMO_EJEMPLOS_CLASE]
    indice = {c["id"]: i for i, c in enumerate(clases)}
    ejemplos = []
    for m in s.scalars(select(Muestra).where(Muestra.proyecto_id == p.id, Muestra.en_papelera.is_(False),
                                             Muestra.clase_id.in_(list(indice))).order_by(Muestra.id)):
        ejemplos.append([str(ruta_muestra(cfg, m)), indice[m.clase_id]])
    return {"tipo": p.tipo, "clases": [c["nombre"] for c in clases],
            "cuentas": [c["ejemplos"] for c in clases], "ejemplos": ejemplos, "columnas": p.columnas}


# --- Acciones desde la web ---------------------------------------------------------------

def encolar(s: Session, cfg: Config, p: Proyecto | None, modulo_id: str, manifiesto: dict, parametros: dict,
            num_ejemplos: int, creado_por: str, tipo: str = "entrenar") -> Trabajo:
    bruta = coste_bruto(manifiesto, num_ejemplos, parametros)
    t = Trabajo(tipo=tipo, proyecto_id=p.id if p else None, modulo_id=modulo_id, parametros=parametros,
                num_ejemplos=num_ejemplos, estimada_bruta=bruta,
                duracion_estimada=bruta * factor_calibracion(s, modulo_id), creado_por=creado_por)
    s.add(t)
    s.flush()
    # SQLite reutiliza los números de lo borrado: que no encuentre los datos ni el punto de control de otro trabajo.
    shutil.rmtree(carpeta_trabajo(cfg, t.id), ignore_errors=True)
    registro.info("Trabajo %d encolado: %s %s (%d ejemplos, %.1f s estimados)", t.id, tipo, modulo_id,
                  num_ejemplos, t.duracion_estimada)
    return t


def trabajo_activo(s: Session, proyecto_id: int) -> Trabajo | None:
    return s.scalar(select(Trabajo).where(Trabajo.proyecto_id == proyecto_id, Trabajo.estado.in_(ESTADOS_ACTIVOS)))


def _cambiar_estado(s: Session, t: Trabajo, desde: tuple[str, ...], hacia: str, **otros) -> bool:
    r = s.execute(update(Trabajo).where(Trabajo.id == t.id, Trabajo.estado.in_(desde))
                  .values(estado=hacia, **otros).execution_options(synchronize_session=False))
    s.refresh(t)
    return r.rowcount == 1


def cancelar(s: Session, cfg: Config, t: Trabajo) -> bool:
    if _cambiar_estado(s, t, ("en_cola", "pausado"), "cancelado", terminado=ahora(), mensaje=""):
        shutil.rmtree(carpeta_trabajo(cfg, t.id), ignore_errors=True)
        return True
    return _cambiar_estado(s, t, ("ejecutando", "pausando"), "cancelando")


def olvidar_proyecto(s: Session, cfg: Config, proyecto_id: int) -> None:
    """Borra los archivos de los trabajos de un proyecto que se va a borrar (las filas se van con él)."""
    for id_ in s.scalars(select(Trabajo.id).where(Trabajo.proyecto_id == proyecto_id)):
        shutil.rmtree(carpeta_trabajo(cfg, id_), ignore_errors=True)


def limpiar_restos(s: Session, cfg: Config, antes_de: float) -> int:
    """Borra las carpetas de trabajos que ya no están activos (de un corte de luz, por ejemplo)."""
    base = Path(cfg.datos) / "trabajos"
    if not base.is_dir():
        return 0
    activos = {str(x) for x in s.scalars(select(Trabajo.id).where(Trabajo.estado.in_(ESTADOS_ACTIVOS)))}
    n = 0
    for c in base.iterdir():
        if c.name.isdigit() and c.name not in activos and c.stat().st_mtime < antes_de:
            shutil.rmtree(c, ignore_errors=True)
            n += 1
    return n


def pausar(s: Session, t: Trabajo, pausable: bool) -> bool:
    if _cambiar_estado(s, t, ("en_cola",), "pausado"):
        return True
    return pausable and _cambiar_estado(s, t, ("ejecutando",), "pausando")


def reanudar(s: Session, t: Trabajo) -> bool:
    return _cambiar_estado(s, t, ("pausado",), "en_cola")


# --- Lado del trabajador -----------------------------------------------------------------

def recuperar_abandonados(s: Session, cfg: Config) -> int:
    """Devuelve a la cola los trabajos cuyo trabajador dejó de dar señales (o atiende la orden que tenían)."""
    limite = ahora() - timedelta(seconds=LATIDO_PERDIDO)
    perdidos = s.scalars(select(Trabajo).where(Trabajo.estado.in_(ESTADOS_EN_MARCHA), Trabajo.latido < limite)).all()
    for t in perdidos:
        t.segundos_previos = segundos_ejecutados(t, t.latido)
        t.tramo_iniciado = None
        if t.estado == "cancelando":
            t.estado, t.terminado = "cancelado", ahora()
            shutil.rmtree(carpeta_trabajo(cfg, t.id), ignore_errors=True)
        elif t.estado == "pausando":
            t.estado, t.con_pausas = "pausado", True
        else:
            t.estado, t.mensaje = "en_cola", "reanudado tras un reinicio del servidor"
            t.con_pausas = True
        registro.warning("Trabajo %d recuperado: el trabajador %s no responde", t.id, t.trabajador)
    return len(perdidos)


def reclamar(s: Session, trabajador: str) -> Trabajo | None:
    """Toma el primer trabajo en cola. La actualización condicionada evita que dos
    trabajadores tomen el mismo."""
    candidatos = s.scalars(select(Trabajo.id).where(Trabajo.estado == "en_cola")
                           .order_by(Trabajo.prioridad.desc(), Trabajo.creado, Trabajo.id).limit(5)).all()
    for id_ in candidatos:
        momento = ahora()
        r = s.execute(update(Trabajo).where(Trabajo.id == id_, Trabajo.estado == "en_cola").values(
            estado="ejecutando", trabajador=trabajador, latido=momento, tramo_iniciado=momento,
            iniciado=func.coalesce(Trabajo.iniciado, momento)).execution_options(synchronize_session=False))
        s.commit()
        if r.rowcount == 1:
            return s.get(Trabajo, id_)
    return None


class _Informador:
    """Callback de Control: guarda el progreso (como mucho cada medio segundo) y devuelve la orden."""

    def __init__(self, fabrica, trabajo_id: int):
        self.fabrica, self.id = fabrica, trabajo_id
        self.ultimo, self.orden = 0.0, "seguir"

    def __call__(self, progreso: float, mensaje: str) -> str:
        momento = time.monotonic()
        if momento - self.ultimo < INTERVALO_INFORME and progreso < 1:
            return self.orden
        self.ultimo = momento
        with self.fabrica() as s:
            s.execute(update(Trabajo).where(Trabajo.id == self.id).values(
                progreso=progreso, mensaje=mensaje, latido=ahora()))
            estado = s.scalar(select(Trabajo.estado).where(Trabajo.id == self.id))
            s.commit()
        # Si el trabajo ya no existe (se borró el proyecto), se cancela.
        self.orden = {"cancelando": "cancelar", "pausando": "pausar", None: "cancelar"}.get(estado, "seguir")
        return self.orden


def _finalizar(s: Session, t: Trabajo, estado: str, mensaje: str = "") -> None:
    momento = ahora()
    t.segundos_previos = segundos_ejecutados(t, momento)
    t.tramo_iniciado = None
    t.estado, t.mensaje = estado, mensaje[:2000]
    if estado == "pausado":
        t.con_pausas = True
    else:
        t.terminado = momento


def _fallar(s: Session, cfg: Config, t: Trabajo, mensaje: str) -> None:
    """Un trabajo fallido no se puede reanudar: se borran sus archivos y, si probaba un módulo, se dice en él."""
    _finalizar(s, t, "fallido", mensaje)
    shutil.rmtree(carpeta_trabajo(cfg, t.id), ignore_errors=True)
    fila = s.get(Modulo, t.modulo_id) if t.tipo == "probar_modulo" else None
    if fila:
        fila.prueba, fila.prueba_mensaje, fila.probado = "fallido", mensaje[:2000], ahora()
        fila.habilitado = False


def _memoria_mb(pid: int) -> float:
    """Memoria que ocupa un proceso (0 si el sistema no lo dice)."""
    try:
        for linea in Path(f"/proc/{pid}/status").read_text().splitlines():
            if linea.startswith("VmRSS:"):
                return int(linea.split()[1]) / 1024
    except (OSError, ValueError, IndexError):
        pass
    return 0.0


def _limite_superado(cfg: Config, t: Trabajo, pid: int) -> str | None:
    """Mensaje si el trabajo pasa del tiempo o de la memoria máximos de config.toml (0 = sin límite)."""
    if cfg.max_minutos and segundos_ejecutados(t) > cfg.max_minutos * 60:
        return f"ha superado el tiempo máximo por entrenamiento ({cfg.max_minutos:g} min)"
    if cfg.max_memoria_mb and _memoria_mb(pid) > cfg.max_memoria_mb:
        return f"ha superado la memoria máxima por entrenamiento ({cfg.max_memoria_mb} MB)"
    return None


def _ejecutar_entrenamiento(s: Session, cfg: Config, t: Trabajo, fabrica) -> None:
    p = s.get(Proyecto, t.proyecto_id)
    fila, manifiesto = info_modulo(s, t.modulo_id)
    algoritmo = cargar_algoritmo(Path(fila.ruta), manifiesto)
    carpeta = carpeta_trabajo(cfg, t.id)
    ruta_instantanea = carpeta / "datos.json"
    if ruta_instantanea.exists():
        inst = json.loads(ruta_instantanea.read_text(encoding="utf-8"))
    else:
        inst = _instantanea(s, cfg, t, p)
        carpeta.mkdir(parents=True, exist_ok=True)
        ruta_instantanea.write_text(json.dumps(inst, ensure_ascii=False), encoding="utf-8")
    s.commit()
    datos = Datos(inst["tipo"], inst["clases"], [(Path(r), c) for r, c in inst["ejemplos"] if Path(r).exists()],
                  cache=carpeta_cache(cfg, p.id), columnas=inst.get("columnas"))
    salida = carpeta / "salida"
    shutil.rmtree(salida, ignore_errors=True)
    salida.mkdir(parents=True)
    control = Control(_Informador(fabrica, t.id), pausable=bool(manifiesto.get("pausable")))
    resultado = algoritmo.entrenar(datos, dict(t.parametros), control, salida, carpeta / "punto")
    s.refresh(t)
    if resultado is PAUSADO:
        _finalizar(s, t, "pausado")
        registro.info("Trabajo %d en pausa al %d %%", t.id, round(t.progreso * 100))
        return
    if not isinstance(resultado, dict):
        raise ErrorModulo("el módulo no ha devuelto métricas")
    _finalizar(s, t, "terminado")
    t.progreso = 1.0
    nombres = s.scalars(select(Modelo.nombre).where(Modelo.proyecto_id == p.id)).all()
    # Uno más que el mayor «Modelo N»: contar los modelos repetiría un nombre después de borrar alguno.
    numero = max([len(nombres), *(int(x[1]) for n in nombres if (x := re.fullmatch(r"Modelo (\d{1,9})", n)))]) + 1
    m = Modelo(proyecto_id=p.id, trabajo_id=t.id, nombre=f"Modelo {numero}", modulo_id=t.modulo_id,
               modulo_version=fila.version, parametros=dict(t.parametros),
               clases=[{"nombre": n, "ejemplos": c} for n, c in zip(inst["clases"], inst["cuentas"])],
               metricas=json.loads(json.dumps(resultado, default=float)), destinos=list(manifiesto["destinos"]),
               duracion=round(t.segundos_previos, 2), creado_por=t.creado_por)
    s.add(m)
    s.flush()
    destino = carpeta_modelo(cfg, p.id, m.id)
    destino.parent.mkdir(parents=True, exist_ok=True)
    shutil.move(str(salida), destino)
    m.bytes = sum(f.stat().st_size for f in destino.rglob("*") if f.is_file())
    t.modelo_id = m.id
    if not t.con_pausas:
        _calibrar(s, t.modulo_id, t.estimada_bruta, t.segundos_previos)
    shutil.rmtree(carpeta, ignore_errors=True)
    registro.info("Trabajo %d terminado: modelo %d del proyecto %s (%.1f s)", t.id, m.id, p.nombre,
                  t.segundos_previos)


def _comprobar_portable(algoritmo, salida: Path, datos, tipo: str) -> None:
    """Si el módulo se puede descargar, el modelo portable debe reconocer igual que el servidor."""
    import numpy as np

    from .exportadores.motor.motor import Modelo as ModeloPortable

    try:
        portable = json.loads(json.dumps(algoritmo.portable(salida)))
    except NotImplementedError:
        raise ErrorModulo(f"{tipo}: el manifiesto tiene destinos pero el módulo no define portable()") from None
    if portable.get("motor") is False:      # un formato propio, que solo entiende su exportador
        return
    entradas = [e for e, _ in datos.ejemplos[:3]]
    servidor = np.array(algoritmo.predecir(salida, entradas), dtype=np.float64)
    modelo = ModeloPortable(portable)
    exportado = np.array([modelo.probabilidades(e) for e in entradas], dtype=np.float64)
    diferencia = float(np.abs(servidor - exportado).max())
    if diferencia > 5e-3 or (servidor.argmax(1) != exportado.argmax(1)).any():
        raise ErrorModulo(f"{tipo}: el modelo para descargar no reconoce igual que el servidor "
                          f"(diferencia {diferencia:.3g})")


def _ejecutar_prueba_modulo(s: Session, cfg: Config, t: Trabajo, fabrica) -> None:
    """Entrena con datos sintéticos de cada tipo del módulo y comprueba que predice."""
    fila, manifiesto = info_modulo(s, t.modulo_id)
    fila.prueba, fila.prueba_mensaje = "probando", ""
    s.commit()
    algoritmo = cargar_algoritmo(Path(fila.ruta), manifiesto)
    informes = []
    with tempfile.TemporaryDirectory(prefix="emml_prueba_") as tmp:
        tipos = manifiesto["tipos"]
        for i, tipo in enumerate(tipos):
            base = Path(tmp) / tipo
            datos = algoritmo.datos_de_prueba(tipo, base / "datos")
            (base / "salida").mkdir(parents=True)
            informar = _Informador(fabrica, t.id)
            control = Control(lambda pr, msg, i=i: informar((i + pr) / len(tipos), f"{tipo}: {msg}"), pausable=False)
            r = algoritmo.entrenar(datos, dict(t.parametros), control, base / "salida", base / "punto")
            if not isinstance(r, dict) or "exactitud" not in r:
                raise ErrorModulo(f"{tipo}: entrenar() no devuelve métricas")
            try:
                prob = algoritmo.predecir(base / "salida", [datos.ejemplos[0][0]])
                if len(prob) != 1 or len(prob[0]) != len(datos.clases):
                    raise ErrorModulo(f"{tipo}: predecir() no devuelve una probabilidad por clase")
            except NotImplementedError:
                pass
            if manifiesto["destinos"]:
                _comprobar_portable(algoritmo, base / "salida", datos, tipo)
            informes.append(f"{tipo}: exactitud {r['exactitud']:.0%}" if r["exactitud"] is not None else tipo)
    s.refresh(t)
    _finalizar(s, t, "terminado", "; ".join(informes))
    t.progreso = 1.0
    primera = fila.probado is None
    fila.prueba, fila.prueba_mensaje, fila.probado = "correcto", t.mensaje, ahora()
    if primera and not fila.integrado and manifiesto.get("habilitar_al_instalar", True):
        # Módulo recién instalado desde el panel: queda habilitado al pasar su primera prueba.
        fila.habilitado = True


def _auditar(cfg: Config, s: Session, t: Trabajo) -> None:
    """Apunta cómo ha acabado el trabajo. Cancelarlo o pausarlo ya lo apunta la petición."""
    if t.estado not in ("terminado", "fallido"):
        return
    correcto = t.estado == "terminado"
    p = s.get(Proyecto, t.proyecto_id) if t.proyecto_id else None
    m = s.get(Modelo, t.modelo_id) if t.modelo_id else None
    tipo = "modulo_comprobado" if t.tipo == "probar_modulo" else f"entrenamiento_{t.estado}"
    auditoria.registrar(cfg.carpeta_registros, tipo, correcto, modulo=t.modulo_id,
                        elemento=t.mensaje if not correcto else m.nombre if m else "",
                        **(auditoria.de_proyecto(p) if p else {}))


def ejecutar(cfg: Config, trabajo_id: int) -> None:
    """Ejecuta un trabajo ya reclamado. Se llama en el proceso hijo (o directamente en las pruebas)."""
    motor = crear_motor(cfg.url_bd)
    fabrica = fabrica_sesiones(motor)
    try:
        with fabrica() as s:
            t = s.get(Trabajo, trabajo_id)
            if t is None:
                return
            try:
                if t.tipo == "probar_modulo":
                    _ejecutar_prueba_modulo(s, cfg, t, fabrica)
                else:
                    _ejecutar_entrenamiento(s, cfg, t, fabrica)
            except Cancelado:
                s.rollback()
                if s.get(Trabajo, trabajo_id) is None:
                    shutil.rmtree(carpeta_trabajo(cfg, trabajo_id), ignore_errors=True)
                    return
                s.refresh(t)
                _finalizar(s, t, "cancelado")
                shutil.rmtree(carpeta_trabajo(cfg, t.id), ignore_errors=True)
                registro.info("Trabajo %d cancelado", t.id)
            except Exception as e:  # noqa: BLE001 - cualquier fallo del módulo se registra
                s.rollback()
                if s.get(Trabajo, trabajo_id, populate_existing=True) is None:   # se borró mientras tanto
                    shutil.rmtree(carpeta_trabajo(cfg, trabajo_id), ignore_errors=True)
                    return
                mensaje = str(e) if isinstance(e, ErrorModulo) else f"{type(e).__name__}: {e}"
                _fallar(s, cfg, t, mensaje)
                registro.error("Trabajo %d fallido: %s\n%s", t.id, mensaje, traceback.format_exc())
            s.commit()
            _auditar(cfg, s, t)
    finally:
        motor.dispose()


def preparar_entorno(cfg: Config) -> None:
    """Variables que leen los módulos: carpeta de datos (pesos preentrenados) y hilos por trabajo."""
    os.environ["ENTRENAMODELOSML_DATOS"] = str(cfg.datos)
    hilos = max(1, (os.cpu_count() or 2) // max(1, cfg.trabajadores))
    os.environ.setdefault("EMML_HILOS", str(hilos))
    for variable in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
        os.environ.setdefault(variable, str(hilos))


def _hijo(cfg: Config, trabajo_id: int) -> None:
    from .principal import configurar_registro

    preparar_entorno(cfg)
    configurar_registro(cfg)
    ejecutar(cfg, trabajo_id)


def procesar_pendientes(cfg: Config, maximo: int = 100) -> int:
    """Ejecuta en este mismo proceso los trabajos en cola (pruebas y depuración)."""
    os.environ["ENTRENAMODELOSML_DATOS"] = str(cfg.datos)
    fabrica = fabrica_sesiones(crear_motor(cfg.url_bd))
    hechos = 0
    while hechos < maximo:
        with fabrica() as s:
            t = reclamar(s, "local")
        if t is None:
            return hechos
        ejecutar(cfg, t.id)
        hechos += 1
    return hechos


def bucle_trabajador(cfg: Config, nombre: str, parar, sondeo: float = 1.0) -> None:
    """Supervisor: reclama trabajos y ejecuta cada uno en un proceso hijo."""
    contexto = mp.get_context("spawn")
    fabrica = fabrica_sesiones(crear_motor(cfg.url_bd))
    with fabrica() as s:
        sincronizar(s, cfg.datos)
        s.commit()
    registro.info("Trabajador %s preparado", nombre)
    from .sistema import LATIDO, despedir, latir
    ultimo_latido = 0.0

    def senal(trabajo_id=None):
        nonlocal ultimo_latido
        if time.monotonic() - ultimo_latido >= LATIDO:
            ultimo_latido = time.monotonic()
            with fabrica() as s:
                latir(s, nombre, datos={"pid": os.getpid(), "trabajo": trabajo_id})

    while not parar.is_set():
        senal()
        with fabrica() as s:
            recuperar_abandonados(s, cfg)
            s.commit()
            t = reclamar(s, nombre)
        if t is None:
            parar.wait(sondeo)
            continue
        registro.info("Trabajador %s ejecuta el trabajo %d (%s)", nombre, t.id, t.modulo_id)
        hijo = contexto.Process(target=_hijo, args=(cfg, t.id), daemon=True)
        hijo.start()
        cancelado_en = None
        while hijo.is_alive():
            hijo.join(0.5)
            senal(t.id)
            with fabrica() as s:
                estado = s.scalar(select(Trabajo.estado).where(Trabajo.id == t.id))
                if estado in ESTADOS_EN_MARCHA:  # el supervisor también da señales de vida
                    s.execute(update(Trabajo).where(Trabajo.id == t.id).values(latido=ahora()))
                    s.commit()
            if estado == "cancelando" and cancelado_en is None:
                cancelado_en = time.monotonic()
            limite = _limite_superado(cfg, t, hijo.pid) if estado == "ejecutando" and hijo.is_alive() else None
            if limite:
                hijo.kill()
                hijo.join()
                with fabrica() as s:
                    tt = s.get(Trabajo, t.id)
                    if tt is not None and tt.estado in ESTADOS_EN_MARCHA:
                        _fallar(s, cfg, tt, limite)
                        s.commit()
                        _auditar(cfg, s, tt)
                registro.warning("Trabajo %d detenido: %s", t.id, limite)
                break
            if (cancelado_en and hijo.is_alive()
                    and time.monotonic() - cancelado_en > cfg.espera_cancelacion) or (parar.is_set() and hijo.is_alive()):
                hijo.kill()
                hijo.join()
                with fabrica() as s:
                    tt = s.get(Trabajo, t.id)
                    if tt is None:   # el proyecto se borró mientras tanto
                        shutil.rmtree(carpeta_trabajo(cfg, t.id), ignore_errors=True)
                    elif parar.is_set() and estado != "cancelando":
                        # Parada del servicio: el trabajo vuelve a la cola.
                        tt.segundos_previos, tt.tramo_iniciado = segundos_ejecutados(tt), None
                        tt.estado, tt.mensaje, tt.con_pausas = "en_cola", "interrumpido al parar el servicio", True
                    else:
                        _finalizar(s, tt, "cancelado", "cancelación forzada")
                        shutil.rmtree(carpeta_trabajo(cfg, t.id), ignore_errors=True)
                    s.commit()
                registro.warning("Trabajo %d detenido a la fuerza", t.id)
        with fabrica() as s:
            tt = s.get(Trabajo, t.id)
            if tt is not None and tt.estado in ESTADOS_EN_MARCHA:
                _fallar(s, cfg, tt, f"el proceso terminó de forma inesperada (código {hijo.exitcode})")
                s.commit()
                _auditar(cfg, s, tt)
    with fabrica() as s:
        despedir(s, nombre)


def _proceso_trabajador(cfg: Config, nombre: str, parar) -> None:
    from .principal import configurar_registro

    configurar_registro(cfg)
    try:
        bucle_trabajador(cfg, nombre, parar)
    except KeyboardInterrupt:
        pass


def lanzar_trabajadores(cfg: Config, cantidad: int):
    """Arranca `cantidad` procesos trabajadores. Devuelve (procesos, evento para pararlos)."""
    contexto = mp.get_context("spawn")
    parar = contexto.Event()
    base = f"{socket.gethostname()}-{os.getpid()}"
    procesos = [contexto.Process(target=_proceso_trabajador, args=(cfg, f"{base}-{i + 1}", parar), daemon=False)
                for i in range(cantidad)]
    for p in procesos:
        p.start()
    return procesos, parar


def parar_trabajadores(procesos, parar, espera: float = 10.0) -> None:
    parar.set()
    limite = time.monotonic() + espera
    for p in procesos:
        p.join(max(0.1, limite - time.monotonic()))
        if p.is_alive():
            p.kill()
