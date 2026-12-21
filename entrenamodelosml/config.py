"""Carga de la configuración desde config.toml con valores por defecto."""

from __future__ import annotations

import os
import tomllib
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class Config:
    datos: Path = field(default_factory=lambda: Path("datos").resolve())
    idioma: str = "es"
    alta_alumnado: bool = True
    bd_url: str = ""
    cookie_segura: bool = True
    duracion_sesion_horas: int = 12
    intentos_max: int = 5
    ventana_intentos_minutos: int = 10
    cuota_proyecto_mb: int = 500
    max_archivo_mb: int = 25
    guardar_originales: bool = False
    # Procesos que entrenan a la vez. En el servidor de referencia (8 hilos, 16 GB) caben 4.
    trabajadores: int = 2
    # Segundos que se espera a que un trabajo atienda la cancelación antes de matarlo.
    espera_cancelacion: float = 5.0
    # Minutos sin pruebas tras los que se cierra el proceso que tiene los modelos en memoria.
    pruebas_inactividad_minutos: float = 10.0
    # Entradas (imágenes, frases o segundos de audio) que se prueban como máximo de una vez.
    pruebas_max_entradas: int = 20
    # Servicio de compilación (`entrenamodelosml compilador`): comprueba que compilan los sketches
    # descargados, aparte del servidor web y de los trabajadores.
    compilacion_arduino_cli: str = ""          # vacío: se busca en el PATH
    compilacion_config_arduino: str = ""       # --config-file de arduino-cli (vacío: el suyo)
    compilacion_procesos: int = 1              # compilaciones a la vez
    compilacion_hilos: int = 2                 # --jobs de cada compilación
    compilacion_prioridad: int = 10            # nice: más alto, menos prioridad que el resto
    compilacion_tiempo_max: int = 900          # segundos
    compilacion_max_por_proyecto: int = 3      # compilaciones pendientes por proyecto
    compilacion_revisar_minutos: float = 10.0  # cada cuánto se revisan arduino-cli, núcleos y librerías

    @property
    def url_bd(self) -> str:
        return self.bd_url or f"sqlite:///{self.datos / 'entrenamodelosml.sqlite'}"

    @property
    def carpeta_registros(self) -> Path:
        return self.datos / "registros"


def cargar(ruta: str | os.PathLike | None = None) -> Config:
    ruta = ruta or os.environ.get("ENTRENAMODELOSML_CONFIG") or "config.toml"
    c = Config()
    p = Path(ruta)
    if p.exists():
        datos = tomllib.loads(p.read_text(encoding="utf-8"))
        g = datos.get("general", {})
        b = datos.get("base_datos", {})
        s = datos.get("seguridad", {})
        d = datos.get("datos", {})
        if g.get("datos"):
            c.datos = Path(g["datos"])
        c.idioma = g.get("idioma", c.idioma)
        c.alta_alumnado = bool(g.get("alta_alumnado", c.alta_alumnado))
        c.bd_url = b.get("url", c.bd_url)
        c.cookie_segura = bool(s.get("cookie_segura", c.cookie_segura))
        c.duracion_sesion_horas = int(s.get("duracion_sesion_horas", c.duracion_sesion_horas))
        c.intentos_max = int(s.get("intentos_max", c.intentos_max))
        c.ventana_intentos_minutos = int(s.get("ventana_intentos_minutos", c.ventana_intentos_minutos))
        c.cuota_proyecto_mb = int(d.get("cuota_proyecto_mb", c.cuota_proyecto_mb))
        c.max_archivo_mb = int(d.get("max_archivo_mb", c.max_archivo_mb))
        c.guardar_originales = bool(d.get("guardar_originales", c.guardar_originales))
        q = datos.get("cola", {})
        c.trabajadores = max(1, int(q.get("trabajadores", c.trabajadores)))
        c.espera_cancelacion = float(q.get("espera_cancelacion", c.espera_cancelacion))
        pr = datos.get("pruebas", {})
        c.pruebas_inactividad_minutos = float(pr.get("inactividad_minutos", c.pruebas_inactividad_minutos))
        c.pruebas_max_entradas = max(1, int(pr.get("max_entradas", c.pruebas_max_entradas)))
        ex = datos.get("exportar", {})  # nombre antiguo de la opción
        cp = datos.get("compilacion", {})
        c.compilacion_arduino_cli = str(cp.get("arduino_cli", ex.get("arduino_cli", c.compilacion_arduino_cli)))
        c.compilacion_config_arduino = str(cp.get("config_arduino", c.compilacion_config_arduino))
        c.compilacion_procesos = max(1, int(cp.get("procesos", c.compilacion_procesos)))
        c.compilacion_hilos = max(1, int(cp.get("hilos", c.compilacion_hilos)))
        c.compilacion_prioridad = min(19, max(0, int(cp.get("prioridad", c.compilacion_prioridad))))
        c.compilacion_tiempo_max = max(60, int(cp.get("tiempo_max", c.compilacion_tiempo_max)))
        c.compilacion_max_por_proyecto = max(1, int(cp.get("max_por_proyecto", c.compilacion_max_por_proyecto)))
        c.compilacion_revisar_minutos = max(1.0, float(cp.get("revisar_minutos", c.compilacion_revisar_minutos)))
    # Las variables de entorno tienen prioridad (útil en Docker).
    c.bd_url = os.environ.get("ENTRENAMODELOSML_BD_URL", c.bd_url)
    if os.environ.get("ENTRENAMODELOSML_DATOS"):
        c.datos = Path(os.environ["ENTRENAMODELOSML_DATOS"])
    if os.environ.get("ENTRENAMODELOSML_COOKIE_SEGURA"):
        c.cookie_segura = os.environ["ENTRENAMODELOSML_COOKIE_SEGURA"].lower() in ("1", "true", "si", "sí")
    return c
