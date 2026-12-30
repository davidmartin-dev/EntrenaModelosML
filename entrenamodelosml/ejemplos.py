"""Clases y ejemplos de un proyecto: alta, movimiento, papelera, importación y exportación.

Estructura en disco de cada proyecto (``<datos>/proyectos/<id>/``):

- ``datos/<id clase>/<id ejemplo>.<ext>``: ejemplos en uso.
- ``papelera/<id ejemplo>.<ext>``: ejemplos con borrado lógico (se pueden restaurar).
- ``miniaturas/<id ejemplo>.jpg``: miniaturas de las imágenes.
- ``originales/<id ejemplo>.<ext>``: originales sin normalizar (solo si se activa en config.toml).
"""

from __future__ import annotations

import io
import json
import logging
import os
import posixpath
import shutil
import tempfile
import zipfile
from dataclasses import dataclass, field
from pathlib import Path

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from . import microbit
from .almacen import carpeta_proyecto, leer_instrucciones
from .config import Config
from .errores import ErrorApi
from .medios import EXTENSIONES, ErrorMedio, decodificar_texto, normalizar, normalizar_filas, separar_por_clase
from .modelos import Clase, Muestra, Proyecto, ahora
from .seguridad import normalizar_nombre

registro = logging.getLogger("entrenamodelosml.datos")

MAX_CLASES = 50
MAX_NOMBRE_CLASE = 60
MAX_MIEMBROS_ZIP = 10_000
FACTOR_ZIP = 20  # un .zip puede descomprimir hasta 20 veces el tamaño máximo de archivo
FORMATO_EXPORTACION = 1


@dataclass
class Resultado:
    """Resumen de una subida: lo que se añadió, los duplicados y lo rechazado."""

    anadidas: int = 0
    duplicadas: int = 0
    rechazadas: list[dict] = field(default_factory=list)
    clases_creadas: list[str] = field(default_factory=list)

    def rechazar(self, nombre: str, motivo: str) -> None:
        if len(self.rechazadas) < 200:
            self.rechazadas.append({"archivo": nombre, "motivo": f"error.{motivo}"})

    def como_dict(self) -> dict:
        return {"anadidas": self.anadidas, "duplicadas": self.duplicadas, "rechazadas": self.rechazadas,
                "clases_creadas": self.clases_creadas}


# --- Rutas de archivos -------------------------------------------------------------------

def ruta_muestra(cfg: Config, m: Muestra) -> Path:
    base = carpeta_proyecto(cfg.datos, m.proyecto_id)
    if m.en_papelera or m.clase_id is None:
        return base / "papelera" / f"{m.id}{m.extension}"
    return base / "datos" / str(m.clase_id) / f"{m.id}{m.extension}"


def ruta_miniatura(cfg: Config, m: Muestra) -> Path:
    return carpeta_proyecto(cfg.datos, m.proyecto_id) / "miniaturas" / f"{m.id}.jpg"


def _escribir(ruta: Path, contenido: bytes) -> None:
    ruta.parent.mkdir(parents=True, exist_ok=True)
    temporal = ruta.with_name(ruta.name + ".tmp")
    temporal.write_bytes(contenido)
    os.replace(temporal, ruta)


def _mover_archivo(origen: Path, destino: Path) -> None:
    if origen == destino or not origen.exists():
        return
    destino.parent.mkdir(parents=True, exist_ok=True)
    os.replace(origen, destino)


# --- Clases ------------------------------------------------------------------------------

def limpiar_nombre_clase(nombre: str) -> str:
    limpio = " ".join(nombre.replace("/", " ").replace("\\", " ").split())[:MAX_NOMBRE_CLASE]
    if not limpio or limpio in (".", ".."):
        raise ErrorApi(422, "nombre_clase_no_valido")
    return limpio


def clase_por_nombre(s: Session, proyecto_id: int, nombre: str) -> Clase | None:
    # Sin distinguir mayúsculas ni tildes («Plátano» = «platano»), igual en SQLite y MySQL.
    nombre = normalizar_nombre(nombre)
    for c in s.scalars(select(Clase).where(Clase.proyecto_id == proyecto_id)):
        if normalizar_nombre(c.nombre) == nombre:
            return c
    return None


def crear_clase(s: Session, proyecto_id: int, nombre: str) -> Clase:
    nombre = limpiar_nombre_clase(nombre)
    if clase_por_nombre(s, proyecto_id, nombre):
        raise ErrorApi(409, "clase_existe")
    total = s.scalar(select(func.count()).select_from(Clase).where(Clase.proyecto_id == proyecto_id))
    if total >= MAX_CLASES:
        raise ErrorApi(409, "demasiadas_clases", max=MAX_CLASES)
    orden = s.scalar(select(func.max(Clase.orden)).where(Clase.proyecto_id == proyecto_id))
    c = Clase(proyecto_id=proyecto_id, nombre=nombre, orden=(orden or 0) + 1)
    s.add(c)
    s.flush()
    return c


def obtener_o_crear_clase(s: Session, proyecto_id: int, nombre: str, resultado: Resultado | None = None) -> Clase:
    nombre = limpiar_nombre_clase(nombre)
    c = clase_por_nombre(s, proyecto_id, nombre)
    if c is None:
        c = crear_clase(s, proyecto_id, nombre)
        if resultado is not None:
            resultado.clases_creadas.append(c.nombre)
    return c


def borrar_clase(s: Session, cfg: Config, clase: Clase) -> int:
    """Borrado lógico: sus ejemplos van a la papelera recordando el nombre de la clase."""
    muestras = s.scalars(select(Muestra).where(Muestra.clase_id == clase.id, Muestra.en_papelera.is_(False))).all()
    enviar_a_papelera(s, cfg, muestras)
    for m in s.scalars(select(Muestra).where(Muestra.clase_id == clase.id)):
        m.clase_id = None
    s.delete(clase)
    shutil.rmtree(carpeta_proyecto(cfg.datos, clase.proyecto_id) / "datos" / str(clase.id), ignore_errors=True)
    return len(muestras)


# --- Ocupación y cuota -------------------------------------------------------------------

def bytes_ocupados(s: Session, proyecto_id: int) -> int:
    """Ejemplos (también los de la papelera) y modelos guardados."""
    from .modelos import Modelo

    ejemplos = s.scalar(select(func.coalesce(func.sum(Muestra.bytes), 0)).where(Muestra.proyecto_id == proyecto_id))
    modelos = s.scalar(select(func.coalesce(func.sum(Modelo.bytes), 0)).where(Modelo.proyecto_id == proyecto_id))
    return int(ejemplos) + int(modelos)


def cuota_bytes(cfg: Config, p: Proyecto) -> int:
    """La del proyecto, si no la de su centro, si no la de la instalación."""
    from .centros import cuota_proyecto_mb

    return cuota_proyecto_mb(cfg, p) * 1024 * 1024


# --- Alta de ejemplos --------------------------------------------------------------------

class _Alta:
    """Añade ejemplos normalizados a una o varias clases de un proyecto, con cuota y duplicados."""

    def __init__(self, s: Session, cfg: Config, p: Proyecto, origen: str):
        self.s, self.cfg, self.p, self.origen = s, cfg, p, origen
        self.resultado = Resultado()
        self.ocupado = bytes_ocupados(s, p.id)
        self.cuota = cuota_bytes(cfg, p)
        # Cuota total del centro (0 = sin límite): lo que ocupan todos sus proyectos.
        from . import centros
        self.cuota_centro = centros.cuota_centro_mb(p.centro) * centros.MB
        self.ocupado_centro = centros.ocupado(s, p.centro_id) if self.cuota_centro else 0
        self.huellas = set(s.scalars(select(Muestra.huella).where(Muestra.proyecto_id == p.id)))
        self.max_archivo = cfg.max_archivo_mb * 1024 * 1024

    def archivo(self, clase: Clase, nombre: str, contenido: bytes, por_palabras: bool = False) -> None:
        if len(contenido) > self.max_archivo:
            self.resultado.rechazar(nombre, "archivo_demasiado_grande")
            return
        try:
            if self.p.tipo == "numeros":
                if os.path.splitext(nombre)[1].lower() not in EXTENSIONES["numeros"]:
                    raise ErrorMedio("tipo_de_archivo")
                self.filas(clase, decodificar_texto(contenido), nombre)
                return
            normalizados = normalizar(self.p.tipo, nombre, contenido, por_palabras)
        except ErrorMedio as e:
            self.resultado.rechazar(nombre, e.motivo)
            return
        for n in normalizados:
            self._guardar(clase, nombre, n, contenido if self.cfg.guardar_originales else None)

    def frases(self, clase: Clase, texto: str) -> None:
        if self.p.tipo == "numeros":
            try:
                self.filas(clase, texto, "")
            except ErrorMedio as e:
                self.resultado.rechazar(texto.strip()[:40], e.motivo)
            return
        for n in normalizar("texto", "frases.txt", texto.encode("utf-8")):
            self._guardar(clase, "", n, None)

    def filas(self, clase: Clase | None, texto: str, nombre: str) -> None:
        """Filas de números. La primera fila del proyecto fija el número de columnas (y sus nombres,
        si el CSV trae cabecera); las que no lo cumplen se rechazan. Si el CSV tiene una columna
        «clase», cada fila va a la suya (se crea si no existe) y no a `clase`."""
        por_clase = separar_por_clase(texto, self.p.columnas)
        if por_clase is not None:
            self._filas_con_clase(por_clase, nombre)
            return
        if clase is None:
            raise ErrorMedio("csv_sin_clase")
        r = normalizar_filas(texto)
        for linea, motivo in r.rechazadas:
            self.resultado.rechazar(linea, motivo)
        self._usar_cabecera(r.cabecera)
        self._guardar_filas(clase, r.filas, nombre)

    def _filas_con_clase(self, r, nombre: str) -> None:
        for linea, motivo in r.rechazadas:
            self.resultado.rechazar(linea, motivo)
        if self.p.columnas and len(self.p.columnas) != len(r.cabecera) and self._hay_filas():
            # Un solo aviso, sin crear clases vacías: no serviría ninguna fila.
            raise ErrorMedio("columnas_distintas")
        # La placa escribe los nombres sin tildes ni signos: se busca también por esa etiqueta.
        clases = self.s.scalars(select(Clase).where(Clase.proyecto_id == self.p.id)
                                .order_by(Clase.orden, Clase.id)).all()
        etiquetas = dict(zip((e.casefold() for e in microbit.etiquetas([c.nombre for c in clases])), clases))
        self._usar_cabecera(r.cabecera, con_otro_numero=True)
        for nombre_clase, filas in r.por_clase.items():
            clase = clase_por_nombre(self.s, self.p.id, nombre_clase) or etiquetas.get(nombre_clase.casefold())
            if clase is None:
                try:
                    clase = obtener_o_crear_clase(self.s, self.p.id, nombre_clase, self.resultado)
                except ErrorApi as e:
                    self.resultado.rechazar(nombre_clase, e.detail["error"].removeprefix("error."))
                    continue
            self._guardar_filas(clase, filas, nombre)

    def _usar_cabecera(self, cabecera: list[str] | None, con_otro_numero: bool = False) -> None:
        columnas = self.p.columnas
        if cabecera and (not columnas or ((con_otro_numero or len(columnas) == len(cabecera))
                                          and not self._hay_filas())):
            self.p.columnas = cabecera

    def _guardar_filas(self, clase: Clase, filas: list, nombre: str) -> None:
        columnas = self.p.columnas
        for n in filas:
            if not columnas:
                columnas = self.p.columnas = [f"x{i + 1}" for i in range(len(n.valores))]
            if len(n.valores) != len(columnas):
                self.resultado.rechazar(n.texto[:40], "columnas_distintas")
                continue
            self._guardar(clase, nombre, n, None)

    def _hay_filas(self) -> bool:
        return self.s.scalar(select(func.count()).select_from(Muestra).where(Muestra.proyecto_id == self.p.id)) > 0

    def _guardar(self, clase: Clase, nombre: str, n, original: bytes | None) -> None:
        if n.huella in self.huellas:
            self.resultado.duplicadas += 1
            return
        tam = len(n.contenido) + len(n.miniatura or b"") + len(original or b"")
        if self.ocupado + tam > self.cuota:
            self.resultado.rechazar(nombre or (n.texto or "")[:40], "cuota_superada")
            return
        if self.cuota_centro and self.ocupado_centro + tam > self.cuota_centro:
            self.resultado.rechazar(nombre or (n.texto or "")[:40], "cuota_centro_superada")
            return
        m = Muestra(proyecto_id=self.p.id, clase_id=clase.id, extension=n.extension, huella=n.huella, bytes=tam,
                    ancho=n.ancho, alto=n.alto, duracion=n.duracion, texto=n.texto, origen=self.origen,
                    nombre_original=os.path.basename(nombre)[:255], clase_nombre=clase.nombre)
        self.s.add(m)
        self.s.flush()
        _escribir(ruta_muestra(self.cfg, m), n.contenido)
        if n.miniatura:
            _escribir(ruta_miniatura(self.cfg, m), n.miniatura)
        if original is not None:
            ext = os.path.splitext(nombre)[1].lower()[:8]
            _escribir(carpeta_proyecto(self.cfg.datos, self.p.id) / "originales" / f"{m.id}{ext}", original)
        self.huellas.add(n.huella)
        self.ocupado += tam
        self.ocupado_centro += tam
        self.resultado.anadidas += 1


def anadir_archivos(s: Session, cfg: Config, p: Proyecto, clase: Clase, archivos: list[tuple[str, bytes]],
                    origen: str, por_palabras: bool = False) -> Resultado:
    alta = _Alta(s, cfg, p, origen)
    for nombre, contenido in archivos:
        alta.archivo(clase, nombre, contenido, por_palabras)
    return alta.resultado


def anadir_frases(s: Session, cfg: Config, p: Proyecto, clase: Clase, texto: str) -> Resultado:
    alta = _Alta(s, cfg, p, "frases")
    alta.frases(clase, texto)
    return alta.resultado


def importar_csv(s: Session, cfg: Config, p: Proyecto, nombre: str, contenido: bytes) -> Resultado:
    """CSV de números con una columna «clase»: cada fila va a su clase."""
    alta = _Alta(s, cfg, p, "archivo")
    if len(contenido) > alta.max_archivo:
        raise ErrorApi(413, "archivo_demasiado_grande")
    try:
        alta.filas(None, decodificar_texto(contenido), nombre)
    except ErrorMedio as e:
        raise ErrorApi(422, e.motivo) from None
    return alta.resultado


# --- .zip --------------------------------------------------------------------------------

def _miembros_zip(zf: zipfile.ZipFile, max_archivo: int):
    """Recorre un .zip de forma segura: sin rutas absolutas ni «..», con límites de tamaño."""
    total = 0
    limite_total = max_archivo * FACTOR_ZIP
    infos = [i for i in zf.infolist() if not i.is_dir()]
    if len(infos) > MAX_MIEMBROS_ZIP:
        raise ErrorApi(413, "zip_demasiados_archivos", max=MAX_MIEMBROS_ZIP)
    for info in infos:
        ruta = posixpath.normpath(info.filename.replace("\\", "/")).lstrip("/")
        partes = [x for x in ruta.split("/") if x]
        if not partes or ".." in partes or any(x.startswith(".") or x == "__MACOSX" for x in partes):
            continue
        if info.file_size > max_archivo:
            yield partes, None, "archivo_demasiado_grande"
            continue
        total += info.file_size
        if total > limite_total:
            raise ErrorApi(413, "zip_demasiado_grande")
        with zf.open(info) as f:
            contenido = f.read(max_archivo + 1)  # no se confía en el tamaño declarado
        if len(contenido) > max_archivo:
            yield partes, None, "archivo_demasiado_grande"
            continue
        yield partes, contenido, None


def abrir_zip(contenido: bytes) -> zipfile.ZipFile:
    try:
        return zipfile.ZipFile(io.BytesIO(contenido))
    except zipfile.BadZipFile:
        raise ErrorApi(422, "zip_no_valido") from None


def importar_zip(s: Session, cfg: Config, p: Proyecto, contenido: bytes, clase_destino: Clase | None,
                 origen: str = "zip", avance=None) -> Resultado:
    """Cada carpeta del .zip es una clase (se crea si no existe). Los archivos sueltos van a
    `clase_destino`. Si hay una sola carpeta raíz que contiene las clases, se salta."""
    alta = _Alta(s, cfg, p, origen)
    extensiones = EXTENSIONES[p.tipo]
    with abrir_zip(contenido) as zf:
        miembros = list(_miembros_zip(zf, alta.max_archivo))
    total = len(miembros)
    utiles = [m for m in miembros if os.path.splitext(m[0][-1])[1].lower() in extensiones]
    # Un .zip creado comprimiendo una carpeta suele tener una carpeta raíz común: se ignora.
    raices = {m[0][0] for m in utiles if len(m[0]) > 1}
    saltar = 1 if len(raices) == 1 and all(len(m[0]) >= 3 for m in utiles) else 0
    for i, (partes, datos, error) in enumerate(miembros):
        if avance:
            avance(i, total, "procesando")
        nombre = "/".join(partes)
        if partes[-1] in ("proyecto.json", "instrucciones.md", "CREDITOS.txt"):
            continue
        if error:
            alta.resultado.rechazar(nombre, error)
            continue
        if os.path.splitext(partes[-1])[1].lower() not in extensiones:
            alta.resultado.rechazar(nombre, "tipo_de_archivo")
            continue
        carpetas = partes[saltar:-1]
        if carpetas:
            clase = obtener_o_crear_clase(s, p.id, carpetas[0], alta.resultado)
        elif clase_destino is not None:
            clase = clase_destino
        else:
            alta.resultado.rechazar(nombre, "zip_sin_carpeta")
            continue
        alta.archivo(clase, partes[-1], datos)
    if avance:
        avance(total, total, "procesando")
    return alta.resultado


def _principio(zf: zipfile.ZipFile, nombre: str, maximo: int) -> bytes:
    """Sin descomprimir el resto: un archivo preparado para ello llenaría la memoria."""
    with zf.open(nombre) as f:
        return f.read(maximo)


def leer_cabecera_exportacion(contenido: bytes) -> dict:
    """Lee proyecto.json e instrucciones.md de un .zip exportado (si los tiene)."""
    with abrir_zip(contenido) as zf:
        nombres = {n.split("/")[-1]: n for n in zf.namelist()}
        datos = {}
        if "proyecto.json" in nombres:
            try:
                datos = json.loads(_principio(zf, nombres["proyecto.json"], 100_000).decode("utf-8"))
            except (ValueError, UnicodeDecodeError):
                datos = {}
        if "instrucciones.md" in nombres:
            datos["instrucciones"] = _principio(zf, nombres["instrucciones.md"], 240_000).decode("utf-8", "replace")
    return datos if isinstance(datos, dict) else {}


def exportar_zip(s: Session, cfg: Config, p: Proyecto, avance=None) -> Path:
    """Crea un .zip temporal con proyecto.json, instrucciones.md y una carpeta por clase."""
    clases = s.scalars(select(Clase).where(Clase.proyecto_id == p.id).order_by(Clase.orden, Clase.id)).all()
    temporal = tempfile.NamedTemporaryFile(prefix="emml_exportar_", suffix=".zip", delete=False)
    temporal.close()
    with zipfile.ZipFile(temporal.name, "w", zipfile.ZIP_DEFLATED) as zf:
        cabecera = {"formato": FORMATO_EXPORTACION, "aplicacion": "EntrenaModelosML", "nombre": p.nombre,
                    "tipo": p.tipo, "exportado": ahora().isoformat(timespec="seconds"),
                    "clases": [{"nombre": c.nombre, "orden": c.orden} for c in clases]}
        if p.columnas:
            cabecera["columnas"] = list(p.columnas)
        zf.writestr("proyecto.json", json.dumps(cabecera, ensure_ascii=False, indent=2))
        instrucciones = leer_instrucciones(cfg.datos, p.id)
        if instrucciones:
            zf.writestr("instrucciones.md", instrucciones)
        muestras = s.scalars(select(Muestra).where(Muestra.proyecto_id == p.id, Muestra.en_papelera.is_(False))
                             .order_by(Muestra.id)).all()
        por_clase = {c.id: [m for m in muestras if m.clase_id == c.id] for c in clases}
        total, hechos = len(muestras), 0
        for c in clases:
            carpeta = c.nombre
            for m in por_clase[c.id]:
                hechos += 1
                if avance:
                    avance(hechos, total, "comprimiendo")
                ruta = ruta_muestra(cfg, m)
                if ruta.exists():
                    # Las imágenes y sonidos ya están comprimidos: se guardan sin volver a comprimir.
                    tipo = zipfile.ZIP_DEFLATED if m.extension in (".txt", ".csv") else zipfile.ZIP_STORED
                    zf.write(ruta, f"{carpeta}/{m.id}{m.extension}", compress_type=tipo)
    return Path(temporal.name)


# --- Mover y papelera --------------------------------------------------------------------

def mover(s: Session, cfg: Config, muestras: list[Muestra], destino: Clase) -> None:
    for m in muestras:
        origen = ruta_muestra(cfg, m)
        m.clase_id = destino.id
        m.clase_nombre = destino.nombre
        m.en_papelera = False
        m.papelera_desde = None
        _mover_archivo(origen, ruta_muestra(cfg, m))


def enviar_a_papelera(s: Session, cfg: Config, muestras: list[Muestra]) -> None:
    clases = {c.id: c.nombre for c in s.scalars(select(Clase).where(Clase.id.in_({m.clase_id for m in muestras})))}
    for m in muestras:
        if m.en_papelera:
            continue
        origen = ruta_muestra(cfg, m)
        m.clase_nombre = clases.get(m.clase_id, m.clase_nombre)
        m.en_papelera = True
        m.papelera_desde = ahora()
        _mover_archivo(origen, ruta_muestra(cfg, m))


def restaurar(s: Session, cfg: Config, p: Proyecto, muestras: list[Muestra]) -> list[str]:
    """Devuelve los ejemplos a su clase; si la clase ya no existe, la vuelve a crear."""
    resultado = Resultado()
    for m in muestras:
        if not m.en_papelera:
            continue
        clase = s.get(Clase, m.clase_id) if m.clase_id else None
        if clase is None:
            clase = obtener_o_crear_clase(s, p.id, m.clase_nombre or "restaurados", resultado)
        origen = ruta_muestra(cfg, m)
        m.clase_id = clase.id
        m.en_papelera = False
        m.papelera_desde = None
        _mover_archivo(origen, ruta_muestra(cfg, m))
    return resultado.clases_creadas


def borrar_definitivamente(s: Session, cfg: Config, muestras: list[Muestra]) -> None:
    base_originales = None
    for m in muestras:
        ruta_muestra(cfg, m).unlink(missing_ok=True)
        ruta_miniatura(cfg, m).unlink(missing_ok=True)
        base_originales = carpeta_proyecto(cfg.datos, m.proyecto_id) / "originales"
        if base_originales.is_dir():
            for f in base_originales.glob(f"{m.id}.*"):
                f.unlink(missing_ok=True)
        s.delete(m)
