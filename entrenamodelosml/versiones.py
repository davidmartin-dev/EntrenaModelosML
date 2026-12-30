"""Aviso de que hay una versión nueva publicada en GitHub.

Una vez al día, el proceso de `servir` pregunta por la última versión publicada y guarda la respuesta en
`datos/version-publicada.json`. La página de acceso de docentes solo lee ese archivo: ni espera a GitHub ni
hace que lo consulte el navegador. Solo se pide la dirección pública; no se envía ningún dato de la instalación.
Sin salida a internet no hay aviso ni error. Se desactiva con `avisar_versiones = false` en config.toml.
"""

from __future__ import annotations

import json
import logging
import os
import re
import urllib.request
from datetime import datetime

from . import __version__
from .config import Config

registro = logging.getLogger("entrenamodelosml.versiones")

REPOSITORIO = "davidmartin-dev/EntrenaModelosML"
URL_API = f"https://api.github.com/repos/{REPOSITORIO}/releases/latest"   # sin borradores ni versiones de prueba
ARCHIVO = "version-publicada.json"
CADA = 24 * 3600
CADA_SI_FALLA = 3600
RE_VERSION = re.compile(r"[vV]?(\d{1,6})\.(\d{1,6})(?:\.(\d{1,6}))?([-.]?(?:a|b|rc|alpha|beta|dev)[-.\d]*)?")


def numeros(version: str) -> tuple[int, int, int, bool] | None:
    """«v2.1.0» → (2, 1, 0, True). El último valor es falso en las de prueba, que van antes que la definitiva."""
    m = RE_VERSION.fullmatch(str(version).strip())
    return (int(m[1]), int(m[2]), int(m[3] or 0), m[4] is None) if m else None


def consultar() -> str:
    """Etiqueta de la última versión publicada."""
    peticion = urllib.request.Request(URL_API, headers={"User-Agent": "EntrenaModelosML", "Accept": "application/vnd.github+json"})
    with urllib.request.urlopen(peticion, timeout=10) as r:
        etiqueta = json.loads(r.read(1_000_000))["tag_name"]
    if numeros(etiqueta) is None:
        raise ValueError(f"etiqueta no reconocida: {etiqueta!r}")
    return etiqueta


def revisar(cfg: Config, estado: dict, momento: datetime) -> None:
    """Consulta GitHub si toca. `estado` recuerda entre vueltas cuándo toca la siguiente."""
    if not cfg.avisar_versiones or (estado.get("version") and momento.timestamp() < estado["version"]):
        return
    archivo = cfg.datos / ARCHIVO
    if "version" not in estado:   # recién arrancado: vale lo consultado hace menos de un día
        try:
            siguiente = archivo.stat().st_mtime + CADA
        except OSError:
            siguiente = 0
        if momento.timestamp() < siguiente:
            estado["version"] = siguiente
            return
    estado["version"] = momento.timestamp() + CADA_SI_FALLA
    try:
        etiqueta = consultar()
    except (OSError, ValueError, KeyError, TypeError) as e:
        registro.info("No se puede consultar la última versión publicada: %s", e)
        return
    temporal = archivo.with_suffix(".tmp")
    temporal.write_text(json.dumps({"etiqueta": etiqueta}), encoding="utf-8")
    os.replace(temporal, archivo)
    estado["version"] = momento.timestamp() + CADA


def nueva(cfg: Config) -> dict | None:
    """Versión publicada y su página, si es posterior a la instalada."""
    if not cfg.avisar_versiones:
        return None
    try:
        etiqueta = json.loads((cfg.datos / ARCHIVO).read_text(encoding="utf-8"))["etiqueta"]
    except (OSError, ValueError, KeyError, TypeError):
        return None
    publicada, instalada = numeros(etiqueta), numeros(__version__)
    if publicada is None or instalada is None or publicada <= instalada:
        return None
    return {"version": etiqueta.lstrip("vV"), "url": f"https://github.com/{REPOSITORIO}/releases/tag/{etiqueta}"}
