"""Instalar y eliminar módulos de algoritmos y exportadores desde un .zip (panel de administración).

Un paquete es un .zip con la carpeta del módulo (o sus archivos en la raíz): manifest.toml,
modulo.py (algoritmo) o exportador.py (exportador) y locales/. Se comprueba antes de copiarlo:

- nada fuera de la carpeta (rutas absolutas, «..», enlaces), como mucho 50 MB y 2000 archivos;
- un manifiesto válido cuyo id no sea el de un módulo integrado;
- si ya hay uno instalado con ese id, solo se sustituye si se pide.

Después, un algoritmo queda deshabilitado hasta que pasa su prueba (se encola sola si tiene sus
dependencias) y un exportador se carga para ver que su código es correcto. Como un módulo es
código que ejecuta el servidor, solo el administrador puede instalarlos.
"""

from __future__ import annotations

import logging
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import threading
import zipfile
from pathlib import Path

from . import exportadores
from . import modulos as mods
from .config import Config

registro = logging.getLogger("entrenamodelosml.paquetes")

MAX_BYTES = 50 * 1024 * 1024
MAX_ARCHIVOS = 2000
# Paquetes de pip permitidos: nombre y, si acaso, extras y versión (nada de opciones de pip).
RE_PIP = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*(\[[A-Za-z0-9,._-]+\])?([<>=!~]=?[A-Za-z0-9.*+!-]+(,[<>=!~]=?[A-Za-z0-9.*+!-]+)*)?$")


# Índices de paquetes además de PyPI que un manifiesto puede pedir con «pip_indice» (solo estos).
INDICES_PIP = {"https://download.pytorch.org/whl/cpu"}   # PyTorch sin CUDA: ~200 MB en vez de 2-4 GB


class ErrorPaquete(Exception):
    def __init__(self, clave: str, **datos):
        super().__init__(clave)
        self.clave, self.datos = clave, datos


def _destino(cfg: Config, tipo: str) -> Path:
    return mods.carpeta_instalados(cfg.datos) if tipo == "algoritmo" else exportadores.carpeta_instalados(cfg.datos)


def _integrados(tipo: str) -> set[str]:
    base = mods.CARPETA_INTEGRADOS if tipo == "algoritmo" else exportadores.CARPETA_INTEGRADOS
    return {c.name for c in base.iterdir() if (c / "manifest.toml").exists()}


def _extraer(archivo: Path, carpeta: Path) -> Path:
    """Extrae el zip con cuidado y devuelve la carpeta que tiene manifest.toml."""
    try:
        z = zipfile.ZipFile(archivo)
    except zipfile.BadZipFile:
        raise ErrorPaquete("paquete_no_valido", motivo="no es un .zip") from None
    with z:
        infos = z.infolist()
        if len(infos) > MAX_ARCHIVOS or sum(i.file_size for i in infos) > MAX_BYTES:
            raise ErrorPaquete("paquete_no_valido", motivo="demasiado grande")
        for i in infos:
            partes = Path(i.filename).parts
            if i.filename.startswith(("/", "\\")) or ".." in partes or ":" in i.filename:
                raise ErrorPaquete("paquete_no_valido", motivo=f"ruta no permitida: {i.filename}")
            if stat.S_ISLNK(i.external_attr >> 16):
                raise ErrorPaquete("paquete_no_valido", motivo=f"enlace no permitido: {i.filename}")
        z.extractall(carpeta)
    manifiestos = [p for p in carpeta.rglob("manifest.toml") if "__MACOSX" not in p.parts]
    raices = [m.parent for m in manifiestos if len(m.relative_to(carpeta).parts) <= 2]
    if len(raices) != 1:
        raise ErrorPaquete("paquete_no_valido", motivo="debe haber un manifest.toml en la raíz o en una sola carpeta")
    return raices[0]


def _tipo(carpeta: Path) -> str:
    if (carpeta / "modulo.py").is_file():
        return "algoritmo"
    if (carpeta / "exportador.py").is_file():
        return "exportador"
    raise ErrorPaquete("paquete_no_valido", motivo="falta modulo.py (algoritmo) o exportador.py (exportador)")


def instalar(cfg: Config, archivo: Path, reemplazar: bool = False) -> dict:
    """Valida el paquete y lo copia a la carpeta de instalados. Devuelve {tipo, id, version, reemplazado}."""
    tmp = Path(cfg.datos) / "tmp"
    tmp.mkdir(parents=True, exist_ok=True)
    trabajo = Path(tempfile.mkdtemp(prefix="paquete-", dir=tmp))
    try:
        raiz = _extraer(archivo, trabajo / "zip")
        tipo = _tipo(raiz)
        import tomllib
        try:
            id_ = tomllib.loads((raiz / "manifest.toml").read_text(encoding="utf-8")).get("id")
        except (tomllib.TOMLDecodeError, UnicodeDecodeError) as e:
            raise ErrorPaquete("paquete_no_valido", motivo=f"manifest.toml: {e}") from None
        if not isinstance(id_, str) or not re.match(r"^[a-z][a-z0-9_]{1,63}$", id_):
            raise ErrorPaquete("paquete_no_valido", motivo="el «id» del manifiesto no es válido")
        if id_ in _integrados(tipo):
            raise ErrorPaquete("paquete_id_integrado", id=id_)
        # El manifiesto se valida con la carpeta ya con su nombre definitivo.
        carpeta = trabajo / id_
        shutil.move(str(raiz), carpeta)
        for p in carpeta.rglob("__pycache__"):
            shutil.rmtree(p, ignore_errors=True)
        try:
            manifiesto = (mods.leer_manifiesto if tipo == "algoritmo" else exportadores.leer_manifiesto)(carpeta)
        except mods.ErrorManifiesto as e:
            raise ErrorPaquete("paquete_manifiesto", problemas="; ".join(e.problemas)) from None
        if tipo == "exportador":
            try:
                exportadores.cargar(carpeta, manifiesto)
            except Exception as e:  # el código del exportador no se puede cargar
                raise ErrorPaquete("paquete_codigo", motivo=f"{type(e).__name__}: {e}"[:300]) from None
        destino = _destino(cfg, tipo) / id_
        reemplazado = destino.exists()
        if reemplazado and not reemplazar:
            raise ErrorPaquete("paquete_ya_instalado", id=id_, version=_version(destino))
        destino.parent.mkdir(parents=True, exist_ok=True)
        if reemplazado:
            shutil.move(str(destino), trabajo / "anterior")
        shutil.move(str(carpeta), destino)
        registro.info("Instalado el %s %s %s%s", tipo, id_, manifiesto["version"],
                      " (sustituye al anterior)" if reemplazado else "")
        return {"tipo": tipo, "id": id_, "version": manifiesto["version"], "reemplazado": reemplazado,
                "dependencias_que_faltan": mods.dependencias_que_faltan(manifiesto) if tipo == "algoritmo" else []}
    finally:
        shutil.rmtree(trabajo, ignore_errors=True)


def _version(carpeta: Path) -> str:
    import tomllib
    try:
        return str(tomllib.loads((carpeta / "manifest.toml").read_text(encoding="utf-8")).get("version", ""))
    except (OSError, tomllib.TOMLDecodeError):
        return ""


def eliminar(cfg: Config, tipo: str, id_: str) -> None:
    """Borra un módulo o exportador instalado (los integrados no se pueden borrar)."""
    if not re.match(r"^[a-z][a-z0-9_]{1,63}$", id_):
        raise ErrorPaquete("paquete_no_encontrado", id=id_)
    carpeta = _destino(cfg, tipo) / id_
    if not carpeta.is_dir():
        raise ErrorPaquete("paquete_integrado" if id_ in _integrados(tipo) else "paquete_no_encontrado", id=id_)
    shutil.rmtree(carpeta)
    registro.info("Eliminado el %s %s", tipo, id_)


# --- Dependencias con pip -----------------------------------------------------------------------

_pip_en_curso: dict[str, dict] = {}
_cerrojo = threading.Lock()


def paquetes_pip(manifiesto: dict) -> list[str]:
    """Lo que hay que pedir a pip: «paquetes_pip» del manifiesto o, si no está, las dependencias."""
    lista = manifiesto.get("paquetes_pip") or manifiesto.get("dependencias", [])
    malos = [p for p in lista if not isinstance(p, str) or not RE_PIP.match(p)]
    if malos:
        raise ErrorPaquete("paquete_pip_no_valido", paquetes=", ".join(map(str, malos)))
    return list(lista)


def opciones_pip(manifiesto: dict) -> list[str]:
    """Opciones de pip que pide el manifiesto, solo de una lista cerrada:

    - «pip_indice»: índice extra de paquetes (uno de INDICES_PIP).
    - «pip_ignorar_version_python = true»: instalar aunque el paquete diga que no admite la versión
      de Python del servidor (esp-ppq 1.3 dice «<3.13» pero funciona en 3.13).
    """
    opciones = []
    indice = manifiesto.get("pip_indice")
    if indice is not None:
        if indice not in INDICES_PIP:
            raise ErrorPaquete("paquete_pip_no_valido", paquetes=str(indice))
        opciones += ["--extra-index-url", indice]
    if manifiesto.get("pip_ignorar_version_python") is True:
        opciones.append("--ignore-requires-python")
    return opciones


def estado_pip(id_: str) -> dict | None:
    with _cerrojo:
        return dict(_pip_en_curso[id_]) if id_ in _pip_en_curso else None


def instalar_dependencias(cfg: Config, id_: str, paquetes: list[str], al_terminar=None,
                          opciones: list[str] | None = None) -> None:
    """Ejecuta pip en segundo plano (en el entorno del servidor, que es el de los trabajadores en la
    instalación clásica y en Docker). El resultado queda en estado_pip(id_) y en el registro."""
    with _cerrojo:
        if id_ in _pip_en_curso and _pip_en_curso[id_]["estado"] == "instalando":
            raise ErrorPaquete("paquete_pip_en_curso", id=id_)
        _pip_en_curso[id_] = {"estado": "instalando", "paquetes": paquetes, "salida": ""}

    def trabajo():
        orden = [sys.executable, "-m", "pip", "install", "--disable-pip-version-check", "--no-input",
                 *(opciones or []), *paquetes]
        try:
            r = subprocess.run(orden, capture_output=True, text=True, timeout=1800)
            ok, salida = r.returncode == 0, (r.stdout + r.stderr)[-4000:]
        except (OSError, subprocess.TimeoutExpired) as e:
            ok, salida = False, str(e)
        with _cerrojo:
            _pip_en_curso[id_] = {"estado": "correcto" if ok else "fallido", "paquetes": paquetes, "salida": salida}
        registro.info("pip install %s para %s: %s", " ".join(paquetes), id_, "correcto" if ok else "fallido")
        if al_terminar:
            try:
                al_terminar(ok)
            except Exception:
                registro.exception("Después de instalar las dependencias de %s", id_)

    threading.Thread(target=trabajo, daemon=True, name=f"pip-{id_}").start()
