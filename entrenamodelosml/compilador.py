"""Servicio de compilación: comprueba con arduino-cli que compilan los sketches descargados.

Compilar un sketch con TensorFlow Lite para un ESP32 tarda minutos y ocupa varios núcleos,
más que entrenar muchos modelos. Por eso no lo hace el servidor web ni los trabajadores de la
cola de entrenamiento, sino este servicio aparte (`entrenamodelosml compilador`), que se puede
instalar como su propio servicio de systemd o en su propio contenedor, con su prioridad (nice) y
su número de compilaciones a la vez.

- Lado del servidor web: `estado()` dice si el servicio está en marcha y qué tiene instalado;
  `faltas()` qué le falta para un sketch; `encolar()` guarda el sketch y lo pone en la cola.
- Lado del servicio: `inventario()` mira arduino-cli, los núcleos y las librerías y lo publica en
  la tabla `servicios` con su señal de vida; `bucle()` toma compilaciones de la cola y las hace.

Ambos lados comparten la base de datos y la carpeta de datos.
"""

from __future__ import annotations

import json
import logging
import multiprocessing as mp
import os
import re
import shutil
import socket
import subprocess
import time
from datetime import timedelta
from pathlib import Path

from sqlalchemy import delete, func, select, update
from sqlalchemy.orm import Session

from .config import Config
from .db import crear_motor, fabrica_sesiones
from .modelos import Compilacion, Servicio, ahora

registro = logging.getLogger("entrenamodelosml.compilador")

LATIDO = 5               # segundos entre dos señales de vida del servicio
LATIDO_PERDIDO = 60      # sin señal desde hace más: el servicio no está en marcha
PENDIENTES = ("en_cola", "compilando")

# Librerías que pueden usar los sketches: cabecera -> (nombre para mostrar, dónde conseguirla).
LIBRERIAS = {
    "Chirale_TensorFlowLite.h": ("Chirale_TensorFlowLite", "arduino-cli lib install Chirale_TensorFlowLite"),
    "ESP_I2S.h": ("ESP_I2S", "viene con el núcleo esp32:esp32 3.x"),
}
# Versión mínima de cada núcleo.
NUCLEO_MINIMO = {"esp32:esp32": "3.0.0"}


def _version(v: str) -> tuple:
    return tuple(int(x) for x in re.findall(r"\d+", v or "")[:3]) or (0,)


def ruta_cli(cfg: Config) -> str | None:
    return cfg.compilacion_arduino_cli or shutil.which("arduino-cli")


def _orden(cfg: Config, cli: str, *args: str) -> list[str]:
    extra = ["--config-file", cfg.compilacion_config_arduino] if cfg.compilacion_config_arduino else []
    return [cli, *extra, *args]


def _json(cfg: Config, cli: str, *args: str) -> dict:
    r = subprocess.run(_orden(cfg, cli, *args, "--format", "json"), capture_output=True, text=True, timeout=120)
    if r.returncode != 0:
        raise RuntimeError((r.stderr or r.stdout).strip()[:300])
    return json.loads(r.stdout or "{}")


# --- Qué hay instalado ----------------------------------------------------------------------

def inventario(cfg: Config) -> dict:
    """arduino-cli, los núcleos (con sus placas) y las cabeceras de las librerías que ve cada núcleo."""
    datos: dict = {"arduino_cli": None, "nucleos": {}, "error": "", "revisado": ahora().isoformat()}
    cli = ruta_cli(cfg)
    if not cli:
        datos["error"] = "arduino-cli no encontrado"
        return datos
    try:
        datos["arduino_cli"] = _json(cfg, cli, "version").get("VersionString") or "?"
        for p in _json(cfg, cli, "core", "list").get("platforms", []):
            version = p.get("installed_version", "")
            placas = [b["fqbn"] for b in p.get("releases", {}).get(version, {}).get("boards", [])]
            nucleo = {"version": version, "placas": placas, "includes": []}
            if placas:
                libs = _json(cfg, cli, "lib", "list", "--all", "--fqbn", placas[0]).get("installed_libraries", [])
                nucleo["includes"] = sorted({h for x in libs for h in x["library"].get("provides_includes") or []})
            datos["nucleos"][p["id"]] = nucleo
    except (OSError, subprocess.TimeoutExpired, RuntimeError, ValueError, KeyError) as e:
        datos["error"] = f"{type(e).__name__}: {e}"[:300]
    return datos


def requisitos_de(sketch: Path, fqbn: str) -> dict:
    """Lo que necesita un sketch: la placa y las librerías conocidas que incluye."""
    includes = set()
    for f in sketch.iterdir():
        if f.suffix in (".ino", ".h", ".cpp"):
            includes |= set(re.findall(r"#include\s*<([^>]+)>", f.read_text(encoding="utf-8", errors="replace")))
    return {"fqbn": fqbn, "includes": sorted(includes & LIBRERIAS.keys())}


def faltas(inv: dict | None, requisitos: dict) -> list[dict]:
    """Lo que falta para compilar: [{tipo, nombre, ayuda}]. Vacío: se puede compilar."""
    if not inv or not inv.get("activo", True):
        return [{"tipo": "servicio", "nombre": "entrenamodelosml compilador", "ayuda": ""}]
    if not inv.get("arduino_cli"):
        return [{"tipo": "arduino_cli", "nombre": "arduino-cli", "ayuda": inv.get("error", "")}]
    partes = requisitos["fqbn"].split(":")
    nucleo_id, placa = ":".join(partes[:2]), ":".join(partes[:3])
    nucleo = inv.get("nucleos", {}).get(nucleo_id)
    minimo = NUCLEO_MINIMO.get(nucleo_id)
    if nucleo is None or (minimo and _version(nucleo["version"]) < _version(minimo)):
        return [{"tipo": "nucleo", "nombre": nucleo_id + (f" ≥ {minimo}" if minimo else ""),
                 "ayuda": f"arduino-cli core install {nucleo_id}"}]
    falta = []
    if nucleo.get("placas") and placa not in nucleo["placas"]:
        falta.append({"tipo": "placa", "nombre": placa, "ayuda": f"actualiza el núcleo {nucleo_id}"})
    for h in requisitos.get("includes", []):
        if h not in nucleo.get("includes", []):
            nombre, ayuda = LIBRERIAS.get(h, (h, ""))
            falta.append({"tipo": "libreria", "nombre": nombre, "ayuda": ayuda})
    return falta


# --- Lado del servidor web -----------------------------------------------------------------

def estado(s: Session) -> dict:
    """El servicio de compilación más reciente: {activo, arduino_cli, nucleos, ...}."""
    sv = s.scalars(select(Servicio).where(Servicio.tipo == "compilador").order_by(Servicio.latido.desc())).first()
    if sv is None:
        return {"activo": False}
    activo = (ahora() - sv.latido).total_seconds() < LATIDO_PERDIDO
    return dict(sv.datos or {}, activo=activo, nombre=sv.nombre, latido=sv.latido.isoformat())


def carpeta(cfg: Config, compilacion_id: int) -> Path:
    return cfg.datos / "compilaciones" / str(compilacion_id)


def pendientes(s: Session, proyecto_id: int) -> int:
    return s.scalar(select(func.count()).select_from(Compilacion).where(
        Compilacion.proyecto_id == proyecto_id, Compilacion.estado.in_(PENDIENTES))) or 0


def encolar(s: Session, cfg: Config, sketch: Path, **campos) -> Compilacion:
    """Copia el sketch a la carpeta de la compilación y la pone en la cola."""
    c = Compilacion(**campos)
    s.add(c)
    s.flush()
    destino = carpeta(cfg, c.id) / sketch.name
    shutil.rmtree(destino.parent, ignore_errors=True)
    shutil.copytree(sketch, destino)
    s.commit()
    return c


def posiciones(s: Session) -> dict[int, int]:
    """Posición en la cola de cada compilación en espera (1 = la siguiente)."""
    ids = s.scalars(select(Compilacion.id).where(Compilacion.estado == "en_cola")
                    .order_by(Compilacion.creado, Compilacion.id)).all()
    return {id_: i + 1 for i, id_ in enumerate(ids)}


# --- Lado del servicio ----------------------------------------------------------------------

def publicar(s: Session, nombre: str, datos: dict | None = None) -> None:
    if datos is not None:  # al revisar, se olvidan los servicios que se pararon a la fuerza hace tiempo
        s.execute(delete(Servicio).where(Servicio.latido < ahora() - timedelta(hours=1)))
    sv = s.get(Servicio, nombre)
    if sv is None:
        sv = Servicio(nombre=nombre, tipo="compilador", datos=datos or {})
        s.add(sv)
    elif datos is not None:
        sv.datos = datos
    sv.latido = ahora()
    s.commit()


def recuperar_abandonadas(s: Session) -> int:
    limite = ahora() - timedelta(seconds=LATIDO_PERDIDO)
    perdidas = s.scalars(select(Compilacion).where(Compilacion.estado == "compilando",
                                                   Compilacion.latido < limite)).all()
    for c in perdidas:
        registro.warning("Compilación %d devuelta a la cola: %s no responde", c.id, c.compilador)
        c.estado, c.compilador = "en_cola", ""
    s.commit()
    return len(perdidas)


def reclamar(s: Session, nombre: str) -> Compilacion | None:
    ids = s.scalars(select(Compilacion.id).where(Compilacion.estado == "en_cola")
                    .order_by(Compilacion.creado, Compilacion.id).limit(5)).all()
    for id_ in ids:
        momento = ahora()
        r = s.execute(update(Compilacion).where(Compilacion.id == id_, Compilacion.estado == "en_cola").values(
            estado="compilando", compilador=nombre, iniciado=momento, latido=momento)
            .execution_options(synchronize_session=False))
        s.commit()
        if r.rowcount == 1:
            return s.get(Compilacion, id_)
    return None


def _resultado(salida: str, ok: bool, fqbn: str) -> tuple[str, str]:
    lineas = [x for x in salida.splitlines() if not x.startswith(("Downloading index", "Error initializing"))]
    resumen = "\n".join(x for x in lineas if re.search(r"Sketch uses|Global variables|El sketch usa|Las variables", x))
    informe = f"arduino-cli compile --fqbn {fqbn}\n\n" + "\n".join(lineas[-80:]) + "\n"
    return resumen, informe


def compilar(cfg: Config, fabrica, c_id: int, parar) -> None:
    """Compila una compilación ya reclamada. Da señales de vida y atiende la cancelación."""
    with fabrica() as s:
        c = s.get(Compilacion, c_id)
        fqbn = c.fqbn
    base = carpeta(cfg, c_id)
    sketches = [d for d in base.iterdir() if d.is_dir() and d.name != "build"] if base.exists() else []
    cli = ruta_cli(cfg)
    if not sketches or not cli:
        estado_final, resumen, informe = "fallida", "", "sin sketch o sin arduino-cli\n"
    else:
        orden = _orden(cfg, cli, "compile", "--fqbn", fqbn, "--jobs", str(cfg.compilacion_hilos),
                       "--build-path", str(base / "build"), str(sketches[0]))
        prioridad = cfg.compilacion_prioridad
        inicio = time.monotonic()
        with open(base / "salida.txt", "w+", encoding="utf-8") as salida:
            proceso = subprocess.Popen(orden, stdout=salida, stderr=subprocess.STDOUT, text=True,
                                       preexec_fn=(lambda: os.nice(prioridad)) if hasattr(os, "nice") else None)
            motivo = ""
            while proceso.poll() is None:
                time.sleep(1)
                with fabrica() as s:
                    actual = s.scalar(select(Compilacion.estado).where(Compilacion.id == c_id))
                    if actual == "compilando":
                        s.execute(update(Compilacion).where(Compilacion.id == c_id).values(latido=ahora()))
                        s.commit()
                if actual != "compilando":
                    motivo = "cancelada"
                elif parar.is_set():
                    motivo = "parada"
                elif time.monotonic() - inicio > cfg.compilacion_tiempo_max:
                    motivo = "tiempo"
                if motivo:
                    proceso.kill()
                    proceso.wait()
                    break
            salida.seek(0)
            texto = salida.read()
        if motivo in ("cancelada", "parada"):
            with fabrica() as s:
                c = s.get(Compilacion, c_id)
                if c is not None and motivo == "parada" and c.estado == "compilando":
                    c.estado, c.compilador = "en_cola", ""  # se retoma al volver el servicio
                    s.commit()
            shutil.rmtree(base / "build", ignore_errors=True)
            if motivo == "cancelada":
                shutil.rmtree(base, ignore_errors=True)
            return
        ok = motivo == "" and proceso.returncode == 0
        resumen, informe = _resultado(texto, ok, fqbn)
        if motivo == "tiempo":
            informe += f"\n(> {cfg.compilacion_tiempo_max} s)\n"
        estado_final = "correcta" if ok else "fallida"
    with fabrica() as s:
        c = s.get(Compilacion, c_id)
        if c is not None:
            c.estado, c.resumen, c.informe, c.terminado = estado_final, resumen, informe, ahora()
            s.commit()
    shutil.rmtree(base, ignore_errors=True)
    registro.info("Compilación %d (%s): %s", c_id, fqbn, estado_final)


def bucle(cfg: Config, nombre: str, parar, sondeo: float = 2.0) -> None:
    fabrica = fabrica_sesiones(crear_motor(cfg.url_bd))
    inv, revisar_en, latido_en = None, 0.0, 0.0
    registro.info("Servicio de compilación %s preparado", nombre)
    while not parar.is_set():
        momento = time.monotonic()
        if momento >= revisar_en:
            inv = inventario(cfg)
            revisar_en = momento + cfg.compilacion_revisar_minutos * 60
            with fabrica() as s:
                publicar(s, nombre, inv)
            latido_en = momento + LATIDO
            if inv.get("error"):
                registro.warning("Compilador %s: %s", nombre, inv["error"])
        elif momento >= latido_en:
            with fabrica() as s:
                publicar(s, nombre)
            latido_en = momento + LATIDO
        with fabrica() as s:
            recuperar_abandonadas(s)
            c = reclamar(s, nombre) if inv and inv.get("arduino_cli") else None
            c_id = c.id if c else None
        if c_id is None:
            parar.wait(sondeo)
            continue
        registro.info("Compilador %s: compilación %d", nombre, c_id)
        # Mientras compila sigue dando señales de vida en un hilo.
        import threading
        fin = threading.Event()

        def latir():
            while not fin.wait(LATIDO):
                with fabrica() as s:
                    publicar(s, nombre)
        hilo = threading.Thread(target=latir, daemon=True)
        hilo.start()
        try:
            compilar(cfg, fabrica, c_id, parar)
        except Exception:
            registro.exception("Error en la compilación %d", c_id)
            with fabrica() as s:
                c = s.get(Compilacion, c_id)
                if c is not None and c.estado == "compilando":
                    c.estado, c.informe, c.terminado = "fallida", "error interno del servicio\n", ahora()
                    s.commit()
        finally:
            fin.set()
    with fabrica() as s:  # al parar, el servidor web deja de ofrecer la comprobación enseguida
        sv = s.get(Servicio, nombre)
        if sv is not None:
            s.delete(sv)
            s.commit()


def _proceso(cfg: Config, nombre: str, parar) -> None:
    from .principal import configurar_registro

    configurar_registro(cfg)
    try:
        bucle(cfg, nombre, parar)
    except KeyboardInterrupt:
        pass


def lanzar(cfg: Config, cantidad: int):
    contexto = mp.get_context("spawn")
    parar = contexto.Event()
    base = f"compilador-{socket.gethostname()}-{os.getpid()}"
    procesos = [contexto.Process(target=_proceso, args=(cfg, f"{base}-{i + 1}", parar)) for i in range(cantidad)]
    for p in procesos:
        p.start()
    return procesos, parar
