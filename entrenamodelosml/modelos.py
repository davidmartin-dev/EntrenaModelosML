"""Modelo de datos (SQLAlchemy 2). Compatible con SQLite y MySQL/MariaDB."""

from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Index, Integer, String, UniqueConstraint
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship

ROLES = ("admin", "docente")
TIPOS_PROYECTO = ("texto", "imagen", "audio")


def ahora() -> datetime:
    return datetime.now(timezone.utc).replace(tzinfo=None)


class Base(DeclarativeBase):
    pass


class Usuario(Base):
    __tablename__ = "usuarios"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    usuario: Mapped[str] = mapped_column(String(64), unique=True)
    nombre: Mapped[str] = mapped_column(String(120), default="")
    clave_hash: Mapped[str] = mapped_column(String(255))
    rol: Mapped[str] = mapped_column(String(16), default="docente")
    activo: Mapped[bool] = mapped_column(Boolean, default=True)
    creado: Mapped[datetime] = mapped_column(DateTime, default=ahora)

    grupos: Mapped[list["Grupo"]] = relationship(back_populates="docente")


class Grupo(Base):
    """Una clase o grupo de alumnos, gestionado por un docente."""

    __tablename__ = "grupos"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    nombre: Mapped[str] = mapped_column(String(120))
    docente_id: Mapped[int] = mapped_column(ForeignKey("usuarios.id"))
    codigo: Mapped[str] = mapped_column(String(16), unique=True)
    activo: Mapped[bool] = mapped_column(Boolean, default=True)
    creado: Mapped[datetime] = mapped_column(DateTime, default=ahora)

    docente: Mapped[Usuario] = relationship(back_populates="grupos")
    proyectos: Mapped[list["Proyecto"]] = relationship(back_populates="grupo")


class Proyecto(Base):
    __tablename__ = "proyectos"
    __table_args__ = (UniqueConstraint("nombre_normalizado", name="uq_proyectos_nombre"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    nombre: Mapped[str] = mapped_column(String(80))
    nombre_normalizado: Mapped[str] = mapped_column(String(80))
    clave_hash: Mapped[str] = mapped_column(String(255))
    tipo: Mapped[str] = mapped_column(String(16))
    grupo_id: Mapped[int | None] = mapped_column(ForeignKey("grupos.id"), nullable=True)
    creado_por: Mapped[str] = mapped_column(String(16), default="docente")
    archivado: Mapped[bool] = mapped_column(Boolean, default=False)
    creado: Mapped[datetime] = mapped_column(DateTime, default=ahora)
    actualizado: Mapped[datetime] = mapped_column(DateTime, default=ahora, onupdate=ahora)
    ultimo_acceso: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    # Cuota de disco del proyecto en MB. Vacía: se usa la de config.toml.
    cuota_mb: Mapped[int | None] = mapped_column(Integer, nullable=True)

    grupo: Mapped[Grupo | None] = relationship(back_populates="proyectos")


class Sesion(Base):
    """Sesión iniciada por un usuario (docente/admin) o en un proyecto (alumnado).

    Solo se guarda la huella SHA-256 del token; el token va en una cookie HttpOnly.
    """

    __tablename__ = "sesiones"

    token_hash: Mapped[str] = mapped_column(String(64), primary_key=True)
    usuario_id: Mapped[int | None] = mapped_column(ForeignKey("usuarios.id", ondelete="CASCADE"), nullable=True)
    proyecto_id: Mapped[int | None] = mapped_column(ForeignKey("proyectos.id", ondelete="CASCADE"), nullable=True)
    creada: Mapped[datetime] = mapped_column(DateTime, default=ahora)
    expira: Mapped[datetime] = mapped_column(DateTime)
    ip: Mapped[str] = mapped_column(String(45), default="")


class IntentoAcceso(Base):
    __tablename__ = "intentos_acceso"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    identidad: Mapped[str] = mapped_column(String(120), index=True)
    ip: Mapped[str] = mapped_column(String(45), index=True)
    momento: Mapped[datetime] = mapped_column(DateTime, default=ahora, index=True)
    exito: Mapped[bool] = mapped_column(Boolean, default=False)


class Clase(Base):
    """Una etiqueta del proyecto (p. ej. «perro»). Los ejemplos se guardan en
    datos/<id de la clase>/, así que renombrar no mueve archivos."""

    __tablename__ = "clases"
    __table_args__ = (UniqueConstraint("proyecto_id", "nombre", name="uq_clases_nombre"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    proyecto_id: Mapped[int] = mapped_column(ForeignKey("proyectos.id", ondelete="CASCADE"), index=True)
    nombre: Mapped[str] = mapped_column(String(60))
    orden: Mapped[int] = mapped_column(Integer, default=0)
    creada: Mapped[datetime] = mapped_column(DateTime, default=ahora)


class Muestra(Base):
    """Un ejemplo de entrenamiento: una imagen, un sonido de 1 s o una frase.

    El archivo está en datos/<clase_id>/<id>.<ext> o, si está en la papelera,
    en papelera/<id>.<ext>.
    """

    __tablename__ = "muestras"
    __table_args__ = (Index("ix_muestras_huella", "proyecto_id", "huella"),
                      Index("ix_muestras_clase", "clase_id", "en_papelera"))

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    proyecto_id: Mapped[int] = mapped_column(ForeignKey("proyectos.id", ondelete="CASCADE"))
    clase_id: Mapped[int | None] = mapped_column(ForeignKey("clases.id", ondelete="SET NULL"), nullable=True)
    # Nombre de la clase cuando se tiró a la papelera, para restaurarla si ya no existe.
    clase_nombre: Mapped[str] = mapped_column(String(60), default="")
    extension: Mapped[str] = mapped_column(String(8))
    huella: Mapped[str] = mapped_column(String(64))
    bytes: Mapped[int] = mapped_column(Integer, default=0)
    ancho: Mapped[int | None] = mapped_column(Integer, nullable=True)
    alto: Mapped[int | None] = mapped_column(Integer, nullable=True)
    duracion: Mapped[float | None] = mapped_column(Float, nullable=True)
    texto: Mapped[str | None] = mapped_column(String(1000), nullable=True)
    origen: Mapped[str] = mapped_column(String(16), default="archivo")
    nombre_original: Mapped[str] = mapped_column(String(255), default="")
    en_papelera: Mapped[bool] = mapped_column(Boolean, default=False)
    papelera_desde: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    creada: Mapped[datetime] = mapped_column(DateTime, default=ahora)
