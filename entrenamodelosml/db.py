"""Conexión a la base de datos y migraciones."""

from __future__ import annotations

from pathlib import Path

from sqlalchemy import create_engine, event
from sqlalchemy.engine import Engine
from sqlalchemy.orm import sessionmaker

CARPETA_MIGRACIONES = Path(__file__).parent / "migraciones"


def crear_motor(url: str) -> Engine:
    if url.startswith("sqlite"):
        motor = create_engine(url, connect_args={"check_same_thread": False, "timeout": 30})

        @event.listens_for(motor, "connect")
        def _pragmas(con, _):  # noqa: ANN001
            cur = con.cursor()
            cur.execute("PRAGMA foreign_keys=ON")
            cur.execute("PRAGMA journal_mode=WAL")
            cur.close()

        return motor
    return create_engine(url, pool_pre_ping=True, pool_recycle=3600)


def fabrica_sesiones(motor: Engine) -> sessionmaker:
    return sessionmaker(bind=motor, expire_on_commit=False)


def configuracion_alembic(url: str):
    from alembic.config import Config as AlembicConfig

    cfg = AlembicConfig()
    cfg.set_main_option("script_location", str(CARPETA_MIGRACIONES))
    cfg.set_main_option("sqlalchemy.url", url.replace("%", "%%"))
    return cfg


def actualizar_esquema(url: str) -> None:
    """Aplica todas las migraciones pendientes (alembic upgrade head)."""
    from alembic import command

    command.upgrade(configuracion_alembic(url), "head")
