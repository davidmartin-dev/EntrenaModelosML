"""Copias de seguridad y migración de la base de datos.

Una copia es un .zip en `datos/copias/` con:

- `copia.json`: versión de la plataforma, revisión del esquema, fecha, motor de base de datos.
- `bd/<tabla>.jsonl`: las filas de cada tabla, una por línea (copia lógica: vale para SQLite y
  para MySQL, y se puede restaurar en cualquiera de los dos).
- `datos/...`: los archivos de los proyectos (ejemplos, modelos, instrucciones) y los módulos y
  exportadores instalados. No se copian lo que se puede regenerar (cachés de rasgos, redes
  preentrenadas, temporales, registros) ni las copias anteriores.

La misma copia lógica de tablas sirve para migrar de SQLite a MySQL: `migrar()`.

Una **copia de un centro** (ADR 0015) tiene el mismo formato, pero solo con las filas y los archivos
de ese centro (más los módulos y exportadores instalados) y se guarda en `datos/copias/centros/<id>/`.
Se restaura con el mismo `restaurar()` en una instalación vacía; luego se crea un administrador con
`entrenamodelosml crear-admin`.
"""

from __future__ import annotations

import json
import logging
import shutil
import zipfile
from datetime import date, datetime
from pathlib import Path

from sqlalchemy import Column, Date, DateTime, ForeignKey, Integer, MetaData, String, Table, func, insert, select, text
from sqlalchemy.engine import Engine

from . import __version__
from .config import Config
from .db import actualizar_esquema, con_prefijo, crear_motor, prefijo_de, revision, separar_prefijo, tablas_existentes
from .modelos import Base, ahora

registro = logging.getLogger("entrenamodelosml.copias")

LOTE = 500
PREFIJO = "copia-"
CARPETAS_DATOS = ("proyectos", "modulos", "exportadores")
EXCLUIR = ("cache",)  # dentro de cada proyecto


class ErrorCopia(Exception):
    pass


def carpeta(cfg: Config, centro_id: int | None = None) -> Path:
    base = Path(cfg.datos) / "copias"
    return base if centro_id is None else base / "centros" / str(int(centro_id))


def tablas() -> list:
    """Tablas de la plataforma en orden de dependencias (las referenciadas, antes)."""
    return list(Base.metadata.sorted_tables)


def _serializable(v):
    if isinstance(v, (datetime, date)):
        return v.isoformat()
    if isinstance(v, (bytes, bytearray)):
        import base64
        return {"$b64": base64.b64encode(v).decode("ascii")}
    return v


def _desde_json(columna, v):
    if v is None:
        return None
    if isinstance(v, dict) and set(v) == {"$b64"}:
        import base64
        return base64.b64decode(v["$b64"])
    if isinstance(columna.type, DateTime) and isinstance(v, str):
        return datetime.fromisoformat(v)
    if isinstance(columna.type, Date) and isinstance(v, str):
        return date.fromisoformat(v)
    return v


def filas(motor: Engine, tabla, donde=None):
    """Recorre las filas de una tabla por lotes (sin cargarlas todas en memoria)."""
    clave = list(tabla.primary_key.columns)
    q = select(tabla).order_by(*clave)
    if donde is not None:
        q = q.where(donde)
    with motor.connect() as c:
        resultado = c.execution_options(stream_results=True).execute(q)
        for fila in resultado.mappings():
            yield dict(fila)


# Tablas que no van en la copia de un centro: son de la instalación o se regeneran.
SIN_COPIA_DE_CENTRO = ("sesiones", "intentos_acceso", "ajustes", "servicios")


def _filtro_centro(tabla, centro_id: int, motor: Engine):
    """(condición, transformar) de las filas de un centro en una tabla, o None si no se copia."""
    from .modelos import Grupo, Proyecto, Usuario

    if tabla.name in SIN_COPIA_DE_CENTRO:
        return None
    del_centro = select(Proyecto.id).where(Proyecto.centro_id == centro_id)
    if tabla.name == "centros":
        return tabla.c.id == centro_id, None
    if tabla.name == "usuarios":
        # Las cuentas del centro y, si un administrador tiene grupos en él, su cuenta como docente y
        # sin contraseña (hay que darle una nueva): la copia nunca lleva claves de administradores.
        duenyos = select(Grupo.docente_id).where(Grupo.centro_id == centro_id)
        condicion = ((Usuario.centro_id == centro_id) & (Usuario.rol != "admin")) | Usuario.id.in_(duenyos)

        def sin_admin(fila):
            if fila.get("rol") == "admin":
                fila = {**fila, "rol": "docente", "clave_hash": "", "centro_id": centro_id}
            return fila
        return condicion, sin_admin
    if "centro_id" in tabla.c:
        return tabla.c.centro_id == centro_id, None
    if "proyecto_id" in tabla.c:
        return tabla.c.proyecto_id.in_(del_centro), None
    return True, None  # módulos y calibración: de la instalación, hacen falta para restaurar


def contar(motor: Engine, tabla) -> int:
    with motor.connect() as c:
        return c.execute(select(func.count()).select_from(tabla)).scalar() or 0


def _escribir_lotes(motor: Engine, tabla, filas_json, avance=None) -> int:
    columnas = {c.name: c for c in tabla.columns}
    lote, n = [], 0
    with motor.begin() as c:
        for fila in filas_json:
            lote.append({k: _desde_json(columnas[k], v) for k, v in fila.items() if k in columnas})
            if len(lote) >= LOTE:
                c.execute(insert(tabla), lote)
                n += len(lote)
                lote = []
                if avance:
                    avance(n)
        if lote:
            c.execute(insert(tabla), lote)
            n += len(lote)
    return n


def _vacia(motor: Engine) -> bool:
    nombres = tablas_existentes(motor)
    return all(t.name not in nombres or contar(motor, t) == 0 for t in tablas())


# --- Crear y restaurar copias ------------------------------------------------------------------

def _archivos(cfg: Config, proyectos: set[int] | None = None):
    """Archivos que van en la copia. Con `proyectos`, solo los de esos proyectos (copia de un centro)."""
    base = Path(cfg.datos)
    for nombre in CARPETAS_DATOS:
        raiz = base / nombre
        if not raiz.is_dir():
            continue
        for f in sorted(raiz.rglob("*")):
            relativa = f.relative_to(base)
            if nombre == "proyectos" and len(relativa.parts) > 2 and relativa.parts[2] in EXCLUIR:
                continue
            # proyectos/<id>/modelos/<id>/graficos: se vuelven a dibujar cuando se piden.
            if nombre == "proyectos" and len(relativa.parts) > 4 and relativa.parts[2] == "modelos" and relativa.parts[4] == "graficos":
                continue
            if nombre == "proyectos" and proyectos is not None and (
                    len(relativa.parts) < 2 or not relativa.parts[1].isdigit()
                    or int(relativa.parts[1]) not in proyectos):
                continue
            if f.is_file() and "__pycache__" not in relativa.parts:
                yield f, relativa


def crear(cfg: Config, motor: Engine | None = None, avance=None, nombre: str | None = None,
          centro_id: int | None = None) -> Path:
    """Crea una copia (de toda la instalación o de un centro) y devuelve su ruta.
    `avance(hechos, total, fase)` informa del progreso."""
    motor = motor or crear_motor(cfg.url_bd)
    destino = carpeta(cfg, centro_id)
    destino.mkdir(parents=True, exist_ok=True)
    nombre = nombre or f"{PREFIJO}{ahora().strftime('%Y%m%d-%H%M%S')}.zip"
    parcial = destino / (nombre + ".parcial")
    filtros = {}
    proyectos = None
    if centro_id is not None:
        from .modelos import Proyecto
        filtros = {t.name: _filtro_centro(t, centro_id, motor) for t in tablas()}
        with motor.connect() as c:
            proyectos = set(c.execute(select(Proyecto.id).where(Proyecto.centro_id == centro_id)).scalars())
    lista = [t for t in tablas() if centro_id is None or filtros[t.name] is not None]
    archivos = list(_archivos(cfg, proyectos))
    total = len(lista) + len(archivos)
    hechos = 0
    resumen = {}
    try:
        with zipfile.ZipFile(parcial, "w", zipfile.ZIP_DEFLATED, compresslevel=1) as z:
            for t in lista:
                n = 0
                donde, transformar = filtros.get(t.name) or (None, None)
                with z.open(f"bd/{t.name}.jsonl", "w") as f:
                    for fila in filas(motor, t, None if donde is True else donde):
                        if transformar:
                            fila = transformar(fila)
                        f.write(json.dumps({k: _serializable(v) for k, v in fila.items()},
                                           ensure_ascii=False).encode("utf-8") + b"\n")
                        n += 1
                resumen[t.name] = n
                hechos += 1
                if avance:
                    avance(hechos, total, "base_datos")
            for f, relativa in archivos:
                z.write(f, "datos/" + relativa.as_posix())
                hechos += 1
                if avance and hechos % 20 == 0:
                    avance(hechos, total, "archivos")
            z.writestr("copia.json", json.dumps({
                "version": __version__, "revision": revision(motor), "fecha": ahora().isoformat(),
                "motor": motor.url.get_backend_name(), "filas": resumen, "archivos": len(archivos),
                "centro": centro_id},
                ensure_ascii=False, indent=1))
        parcial.rename(destino / nombre)
    except BaseException:
        parcial.unlink(missing_ok=True)
        raise
    registro.info("Copia de seguridad creada: %s (%d archivos)", nombre, len(archivos))
    return destino / nombre


def listar(cfg: Config, centro_id: int | None = None) -> list[dict]:
    salida = []
    base = carpeta(cfg, centro_id)
    if not base.is_dir():
        return salida
    for f in sorted(base.iterdir(), reverse=True):
        if f.name.startswith(PREFIJO) and (f.suffix == ".zip" or f.name.endswith(".zip.parcial")):
            info = {"nombre": f.name.removesuffix(".parcial"), "tamano": f.stat().st_size,
                    "fecha": datetime.fromtimestamp(f.stat().st_mtime).isoformat(timespec="seconds"),
                    "en_curso": f.name.endswith(".parcial")}
            salida.append(info)
    return salida


def ruta_valida(cfg: Config, nombre: str, centro_id: int | None = None) -> Path | None:
    if "/" in nombre or "\\" in nombre or not nombre.startswith(PREFIJO) or not nombre.endswith(".zip"):
        return None
    ruta = carpeta(cfg, centro_id) / nombre
    return ruta if ruta.is_file() else None


def podar(cfg: Config, conservar: int, centro_id: int | None = None) -> list[str]:
    """Borra las copias más antiguas y deja las `conservar` más recientes."""
    copias = [c for c in listar(cfg, centro_id) if not c["en_curso"]]
    borradas = []
    for c in copias[conservar:]:
        (carpeta(cfg, centro_id) / c["nombre"]).unlink(missing_ok=True)
        borradas.append(c["nombre"])
    return borradas


def leer_info(ruta: Path) -> dict:
    with zipfile.ZipFile(ruta) as z:
        return json.loads(z.read("copia.json"))


def restaurar(cfg: Config, ruta: Path, forzar: bool = False, avance=None) -> dict:
    """Restaura una copia en la base de datos y la carpeta de datos de cfg.

    La base de datos debe estar vacía (instalación nueva) salvo con `forzar`, que primero borra
    todas las filas. La copia debe ser de la misma revisión del esquema o anterior."""
    motor = crear_motor(cfg.url_bd)
    with zipfile.ZipFile(ruta) as z:
        info = json.loads(z.read("copia.json"))
        nombres = set(z.namelist())
        for n in nombres:
            if n.startswith("/") or ".." in Path(n).parts:
                raise ErrorCopia(f"ruta no válida en la copia: {n}")
        actualizar_esquema(cfg.url_bd)
        actual = revision(motor)
        if info.get("revision") and actual and info["revision"] > actual:
            raise ErrorCopia(f"la copia es de una versión más nueva del esquema ({info['revision']} > {actual})")
        if not _vacia(motor):
            if not forzar:
                raise ErrorCopia("la base de datos no está vacía (usa --forzar para sustituir su contenido)")
            with motor.begin() as c:
                for t in reversed(tablas()):
                    c.execute(t.delete())
        lista = tablas()
        resumen = {}
        # Copia de antes de los centros (1.x): todo pasa al «Centro por defecto», como en la migración 0008.
        sin_centros = "bd/centros.jsonl" not in nombres and any(f"bd/{t}.jsonl" in nombres for t in ("usuarios", "grupos", "proyectos"))
        if sin_centros:
            centros = next(t for t in lista if t.name == "centros")
            with motor.begin() as c:
                c.execute(insert(centros), [{"id": 1, "nombre": "Centro por defecto", "activo": True, "ajustes": {},
                                             "creado": ahora()}])
            resumen["centros"] = 1
        for i, t in enumerate(lista):
            archivo = f"bd/{t.name}.jsonl"
            if archivo not in nombres:
                continue
            con_centro = sin_centros and "centro_id" in t.c
            with z.open(archivo) as f:
                filas_json = (json.loads(linea) for linea in f if linea.strip())
                if con_centro:
                    filas_json = ({**fila, "centro_id": fila.get("centro_id") or 1} for fila in filas_json)
                resumen[t.name] = _escribir_lotes(motor, t, filas_json)
            if avance:
                avance(i + 1, len(lista), "base_datos")
        base = Path(cfg.datos)
        for nombre in CARPETAS_DATOS:
            if forzar:
                shutil.rmtree(base / nombre, ignore_errors=True)
        archivos = [n for n in nombres if n.startswith("datos/") and not n.endswith("/")]
        for i, n in enumerate(archivos):
            destino = base / n.removeprefix("datos/")
            destino.parent.mkdir(parents=True, exist_ok=True)
            with z.open(n) as origen, open(destino, "wb") as f:
                shutil.copyfileobj(origen, f)
            if avance and i % 20 == 0:
                avance(i + 1, len(archivos), "archivos")
    _ajustar_secuencias(motor)
    registro.info("Copia %s restaurada", ruta.name)
    return {"filas": resumen, "archivos": len(archivos), "copia": info}


# --- Migración entre bases de datos ------------------------------------------------------------

def _ajustar_secuencias(motor: Engine) -> None:
    """PostgreSQL necesitaría ajustar secuencias; SQLite y MySQL continúan desde el máximo."""
    return None


def probar_permisos(motor: Engine) -> None:
    """Crea, cambia y borra dos tablas de prueba: si al usuario le falta algún permiso, falla aquí y no a
    mitad de la instalación. No toca ninguna otra tabla."""
    from alembic.migration import MigrationContext
    from alembic.operations import Operations

    meta = MetaData()
    nombre = prefijo_de(motor) + "emml_prueba"
    a = Table(nombre + "_a", meta, Column("id", Integer, primary_key=True), mysql_engine="InnoDB")
    b = Table(nombre + "_b", meta, Column("id", Integer, primary_key=True), Column("a_id", ForeignKey(a.c.id)),
              Column("texto", String(20), index=True), mysql_engine="InnoDB")
    try:
        meta.drop_all(motor)  # por si una prueba anterior no tenía permiso para borrarlas
        meta.create_all(motor)
        with motor.begin() as c:
            Operations(MigrationContext.configure(c)).add_column(b.name, Column("otra", Integer))
            c.execute(insert(a), [{"id": 1}])
            c.execute(insert(b), [{"id": 1, "a_id": 1, "texto": "x"}])
            c.execute(b.update().values(texto="y"))
            c.execute(select(b)).all()
            c.execute(b.delete())
    finally:
        meta.drop_all(motor)


def probar_conexion(url: str, permisos: bool = False) -> dict:
    """Conecta y dice si la base de datos está vacía. Lanza la excepción de SQLAlchemy si falla.
    Con `permisos` comprueba también que el usuario puede crear y cambiar tablas."""
    motor = crear_motor(url)
    try:
        with motor.connect() as c:
            version = c.execute(text("SELECT VERSION()")).scalar() if motor.url.get_backend_name() != "sqlite" \
                else c.execute(text("SELECT sqlite_version()")).scalar()
        if permisos:
            probar_permisos(motor)
        return {"version": str(version), "vacia": _vacia(motor), "motor": motor.url.get_backend_name()}
    finally:
        motor.dispose()


def migrar(origen_url: str, destino_url: str, avance=None) -> dict:
    """Copia todas las filas de una base de datos a otra vacía (crea el esquema) y comprueba que
    el número de filas coincide. El origen no se toca."""
    origen = crear_motor(origen_url)
    destino = crear_motor(destino_url)
    try:
        actualizar_esquema(destino_url)
        if not _vacia(destino):
            raise ErrorCopia("la base de datos de destino no está vacía")
        if revision(origen) != revision(destino):
            raise ErrorCopia("las dos bases de datos tienen versiones distintas del esquema")
        lista = tablas()
        totales = {t.name: contar(origen, t) for t in lista}
        total = sum(totales.values()) or 1
        hechos = 0
        for t in lista:
            base = hechos
            n = _escribir_lotes(destino, t, filas(origen, t),
                                avance=(lambda k, base=base: avance(base + k, total, "copiando")) if avance else None)
            hechos = base + n
            if avance:
                avance(hechos, total, "copiando")
        if avance:
            avance(total, total, "comprobando")
        diferencias = {t.name: (totales[t.name], contar(destino, t)) for t in lista
                       if totales[t.name] != contar(destino, t)}
        if diferencias:
            raise ErrorCopia(f"no coinciden las filas copiadas: {diferencias}")
        return {"filas": totales, "total": sum(totales.values())}
    finally:
        origen.dispose()
        destino.dispose()


def url_mysql(servidor: str, puerto: int, base: str, usuario: str, clave: str, prefijo: str = "") -> str:
    from sqlalchemy.engine import URL
    url = URL.create("mysql+pymysql", username=usuario, password=clave, host=servidor, port=puerto,
                      database=base, query={"charset": "utf8mb4"}).render_as_string(hide_password=False)
    return con_prefijo(url, prefijo)


def lineas_config(url: str) -> str:
    """Las líneas de [base_datos] de config.toml para una URL (el prefijo va en su propia línea)."""
    limpia, prefijo = separar_prefijo(url)
    return f'url = "{limpia.render_as_string(hide_password=False)}"\nprefijo = "{prefijo}"'


