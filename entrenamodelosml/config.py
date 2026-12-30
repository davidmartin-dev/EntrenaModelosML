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
    # Preguntar a GitHub una vez al día si hay una versión nueva, para avisar en el acceso de docentes.
    avisar_versiones: bool = True
    bd_url: str = ""
    # Texto delante de los nombres de las tablas, para compartir la base de datos con otras aplicaciones.
    bd_prefijo: str = ""
    cookie_segura: bool = True
    duracion_sesion_horas: int = 12
    intentos_max: int = 5
    ventana_intentos_minutos: int = 10
    cuota_proyecto_mb: int = 500
    max_archivo_mb: int = 25
    guardar_originales: bool = False
    # Procesos que entrenan a la vez. En el servidor de referencia (8 hilos, 16 GB) caben 4.
    trabajadores: int = 2
    # Tiempo y memoria máximos de cada entrenamiento (0 = sin límite). Si se pasa, se detiene y queda como fallido.
    max_minutos: float = 0
    max_memoria_mb: int = 0
    # Segundos que se espera a que un trabajo atienda la cancelación antes de matarlo.
    espera_cancelacion: float = 5.0
    # Minutos sin pruebas tras los que se cierra el proceso que tiene los modelos en memoria.
    pruebas_inactividad_minutos: float = 10.0
    # Entradas (imágenes, frases o segundos de audio) que se prueban como máximo de una vez.
    pruebas_max_entradas: int = 20
    # Épocas máximas de cualquier entrenamiento (0 = las que permita cada algoritmo). Lo fija el perfil.
    max_epocas: int = 0
    # Perfil de recursos elegido en el panel (pequeno, medio, grande, personalizado) o "" si ninguno.
    perfil: str = ""
    # Caducidad de proyectos (0 = desactivada): se archivan tras N días sin uso y se borran
    # definitivamente tras M días archivados.
    caducidad_archivar_dias: int = 0
    caducidad_borrar_dias: int = 0
    # Copias de seguridad automáticas (datos/copias/).
    copias_diarias: bool = False
    copias_hora: int = 3
    copias_conservar: int = 7
    exportadores_deshabilitados: list = field(default_factory=list)
    # Meses completos que se guarda la auditoría, además del actual (0 = siempre).
    auditoria_conservar_meses: int = 12
    # Permitir que el panel instale con pip las dependencias de los módulos.
    modulos_instalar_dependencias: bool = True

    @property
    def url_bd(self) -> str:
        """URL de la base de datos; si hay prefijo de tablas, lo lleva (ver db.con_prefijo)."""
        from .db import con_prefijo
        return con_prefijo(self.bd_url or f"sqlite:///{self.datos / 'entrenamodelosml.sqlite'}", self.bd_prefijo)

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
        c.avisar_versiones = bool(g.get("avisar_versiones", c.avisar_versiones))
        c.bd_url = b.get("url", c.bd_url)
        c.bd_prefijo = b.get("prefijo", c.bd_prefijo).strip()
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
        c.max_minutos = max(0.0, float(q.get("max_minutos", c.max_minutos)))
        c.max_memoria_mb = max(0, int(q.get("max_memoria_mb", c.max_memoria_mb)))
        pr = datos.get("pruebas", {})
        c.pruebas_inactividad_minutos = float(pr.get("inactividad_minutos", c.pruebas_inactividad_minutos))
        c.pruebas_max_entradas = max(1, int(pr.get("max_entradas", c.pruebas_max_entradas)))
        c.max_epocas = max(0, int(q.get("max_epocas", c.max_epocas)))
        ca = datos.get("caducidad", {})
        c.caducidad_archivar_dias = max(0, int(ca.get("archivar_dias", c.caducidad_archivar_dias)))
        c.caducidad_borrar_dias = max(0, int(ca.get("borrar_dias", c.caducidad_borrar_dias)))
        co = datos.get("copias", {})
        c.copias_diarias = bool(co.get("diarias", c.copias_diarias))
        c.copias_hora = min(23, max(0, int(co.get("hora", c.copias_hora))))
        c.copias_conservar = max(1, int(co.get("conservar", c.copias_conservar)))
        au = datos.get("auditoria", {})
        c.auditoria_conservar_meses = max(0, int(au.get("conservar_meses", c.auditoria_conservar_meses)))
        mo = datos.get("modulos", {})
        c.modulos_instalar_dependencias = bool(mo.get("instalar_dependencias", c.modulos_instalar_dependencias))
    # Las variables de entorno tienen prioridad (útil en Docker).
    c.bd_url = os.environ.get("ENTRENAMODELOSML_BD_URL", c.bd_url)
    c.bd_prefijo = os.environ.get("ENTRENAMODELOSML_BD_PREFIJO", c.bd_prefijo).strip()
    if os.environ.get("ENTRENAMODELOSML_DATOS"):
        c.datos = Path(os.environ["ENTRENAMODELOSML_DATOS"])
    if os.environ.get("ENTRENAMODELOSML_COOKIE_SEGURA"):
        c.cookie_segura = os.environ["ENTRENAMODELOSML_COOKIE_SEGURA"].lower() in ("1", "true", "si", "sí")
    if os.environ.get("ENTRENAMODELOSML_TRABAJADORES", "").isdigit():
        c.trabajadores = max(1, int(os.environ["ENTRENAMODELOSML_TRABAJADORES"]))
    return c
