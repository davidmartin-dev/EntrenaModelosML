"""Conexión a la base de datos y migraciones."""

from __future__ import annotations

import re
from pathlib import Path

from sqlalchemy import Column, MetaData, String, Table, create_engine, event, inspect, select
from sqlalchemy.engine import URL, Engine, make_url
from sqlalchemy.orm import sessionmaker
from sqlalchemy.schema import DropTable

from .modelos import Base, NombreTabla

CARPETA_MIGRACIONES = Path(__file__).parent / "migraciones"


# El prefijo de las tablas viaja en la URL (`...?prefijo=ml_`), así cada conexión lleva el suyo: al migrar,
# el origen y el destino pueden tener prefijos distintos. Lo pone `Config.url_bd` a partir de config.toml.
PARAMETRO_PREFIJO = "prefijo"
PREFIJO_VALIDO = re.compile(r"[a-z][a-z0-9_]{0,19}")


class ErrorBaseDatos(Exception):
    """La base de datos no se puede usar tal como está; el mensaje dice qué hacer."""


def validar_prefijo(prefijo: str) -> str:
    """Minúsculas porque MySQL, según el sistema, distingue o no las mayúsculas en los nombres de tabla."""
    if prefijo and not PREFIJO_VALIDO.fullmatch(prefijo):
        raise ErrorBaseDatos(f"el prefijo de las tablas «{prefijo}» no vale: usa de 1 a 20 letras minúsculas sin "
                             "tilde, números o guiones bajos, empezando por letra (por ejemplo, ml_)")
    return prefijo


def con_prefijo(url: str, prefijo: str) -> str:
    """Añade el prefijo a una URL de base de datos (sin prefijo, la deja igual)."""
    if not validar_prefijo(prefijo):
        return url
    return f"{url}{'&' if '?' in url else '?'}{PARAMETRO_PREFIJO}={prefijo}"


def separar_prefijo(url: str) -> tuple[URL, str]:
    """La URL para SQLAlchemy, sin el prefijo, y el prefijo."""
    u = make_url(url)
    prefijo = u.query.get(PARAMETRO_PREFIJO, "")
    return u.difference_update_query([PARAMETRO_PREFIJO]), validar_prefijo(prefijo)


def _poner_prefijo(motor: Engine, prefijo: str) -> None:
    """Hace que el motor escriba el prefijo delante de los nombres de tabla de la plataforma."""
    dialecto = motor.dialect

    class Preparador(dialecto.preparer):
        def quote(self, ident, *args, **kw):
            if isinstance(ident, NombreTabla):
                ident = prefijo + str(ident)
            return super().quote(ident, *args, **kw)

    # MySQL vuelve a crear `identifier_preparer` al conectar, a partir de `preparer`.
    dialecto.preparer = Preparador
    dialecto.identifier_preparer = Preparador(dialecto)


def prefijo_de(motor: Engine) -> str:
    return getattr(motor, "prefijo_tablas", "")


def tablas_existentes(motor: Engine) -> set[str]:
    """Tablas de la plataforma que hay en la base de datos, por su nombre sin prefijo."""
    hay = set(inspect(motor).get_table_names())
    return {n for n in (*Base.metadata.tables, "alembic_version") if prefijo_de(motor) + n in hay}


def crear_motor(url: str) -> Engine:
    limpia, prefijo = separar_prefijo(url)
    motor = _crear_motor(limpia)
    motor.prefijo_tablas = prefijo
    if prefijo:
        _poner_prefijo(motor, prefijo)
    return motor


def _crear_motor(url: URL) -> Engine:
    if url.get_backend_name() == "sqlite":
        motor = create_engine(url, connect_args={"check_same_thread": False, "timeout": 30})

        @event.listens_for(motor, "connect")
        def _pragmas(con, _):  # noqa: ANN001
            cur = con.cursor()
            cur.execute("PRAGMA foreign_keys=ON")
            cur.execute("PRAGMA journal_mode=WAL")
            cur.close()

        return motor
    return create_engine(url, pool_pre_ping=True, pool_recycle=3600)


def borrar_tablas(url: str) -> list[str]:
    """Borra las tablas de la plataforma (y solo esas) y devuelve sus nombres."""
    motor = crear_motor(url)
    try:
        hay = tablas_existentes(motor)
        if not hay:
            return []
        comprobar_tablas_ajenas(url)
        with motor.begin() as c:
            for tabla in reversed(Base.metadata.sorted_tables):
                if tabla.name in hay:
                    c.execute(DropTable(tabla))
            c.execute(DropTable(_tabla_version(), if_exists=True))
        return sorted(prefijo_de(motor) + n for n in hay)
    finally:
        motor.dispose()


def _tabla_version() -> Table:
    return Table(NombreTabla("alembic_version", None), MetaData(), Column("version_num", String(32), primary_key=True))


def revision(motor: Engine) -> str | None:
    """Versión del esquema que hay en la base de datos (None si no hay tablas)."""
    if "alembic_version" not in tablas_existentes(motor):
        return None
    with motor.connect() as c:
        return c.execute(select(_tabla_version().c.version_num)).scalar()


def fabrica_sesiones(motor: Engine) -> sessionmaker:
    return sessionmaker(bind=motor, expire_on_commit=False)


def configuracion_alembic(url: str):
    from alembic.config import Config as AlembicConfig

    limpia, prefijo = separar_prefijo(url)
    cfg = AlembicConfig()
    cfg.set_main_option("script_location", str(CARPETA_MIGRACIONES))
    cfg.set_main_option("sqlalchemy.url", limpia.render_as_string(hide_password=False).replace("%", "%%"))
    cfg.attributes["prefijo"] = prefijo
    return cfg


def comprobar_tablas_ajenas(url: str) -> None:
    """Avisa antes de tocar nada si la base de datos es de otra aplicación con tablas del mismo nombre."""
    from alembic.script import ScriptDirectory

    motor = crear_motor(url)
    try:
        hay = tablas_existentes(motor)
        if not hay:
            return
        if "alembic_version" in hay:
            actual = revision(motor)
            conocidas = {r.revision for r in ScriptDirectory.from_config(configuracion_alembic(url)).walk_revisions()}
            if actual is None or actual in conocidas:
                return
            if hay != {"alembic_version"} and re.fullmatch(r"\d{4}", actual):
                raise ErrorBaseDatos(f"la base de datos es de una versión más nueva de la plataforma (esquema {actual})")
    finally:
        motor.dispose()
    raise ErrorBaseDatos(
        "en la base de datos ya hay tablas de otra aplicación con los mismos nombres ("
        + ", ".join(sorted(prefijo_de(motor) + n for n in hay)) + "). Pon un prefijo distinto en [base_datos] de "
        "config.toml, por ejemplo: prefijo = \"ml_\"")


def actualizar_esquema(url: str) -> None:
    """Aplica todas las migraciones pendientes (alembic upgrade head)."""
    from alembic import command

    comprobar_tablas_ajenas(url)
    command.upgrade(configuracion_alembic(url), "head")
