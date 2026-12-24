"""Modelo de datos (SQLAlchemy 2). Compatible con SQLite y MySQL/MariaDB."""

from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy import JSON, BigInteger, Boolean, DateTime, Float, ForeignKey, Index, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship
from sqlalchemy.sql.elements import quoted_name

ROLES = ("admin", "director", "docente")
NOMBRE_CENTRO_POR_DEFECTO = "Centro por defecto"
TIPOS_PROYECTO = ("texto", "imagen", "audio", "numeros")


def ahora() -> datetime:
    return datetime.now(timezone.utc).replace(tzinfo=None)


class NombreTabla(quoted_name):
    """Nombre de una tabla de la plataforma. Es un texto normal, pero se distingue de los demás nombres
    del SQL (hay columnas que se llaman igual que una tabla): `db.crear_motor` le pone delante el prefijo."""


class Base(DeclarativeBase):
    pass


class Centro(Base):
    """Un centro educativo. Sus ajustes (JSON) mandan sobre los de la instalación en lo que se pueda
    fijar por centro: cuotas, caducidad y módulos y exportadores deshabilitados. Ver ADR 0015."""

    __tablename__ = NombreTabla("centros", None)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    nombre: Mapped[str] = mapped_column(String(120))
    activo: Mapped[bool] = mapped_column(Boolean, default=True)
    ajustes: Mapped[dict | None] = mapped_column(JSON, nullable=True, default=dict)
    creado: Mapped[datetime] = mapped_column(DateTime, default=ahora)


class Usuario(Base):
    __tablename__ = NombreTabla("usuarios", None)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    usuario: Mapped[str] = mapped_column(String(64), unique=True)
    nombre: Mapped[str] = mapped_column(String(120), default="")
    clave_hash: Mapped[str] = mapped_column(String(255))
    rol: Mapped[str] = mapped_column(String(16), default="docente")
    # Centro del docente o director. El del administrador es su centro «de casa» (el de sus grupos).
    centro_id: Mapped[int | None] = mapped_column(ForeignKey("centros.id"), nullable=True, index=True)
    activo: Mapped[bool] = mapped_column(Boolean, default=True)
    creado: Mapped[datetime] = mapped_column(DateTime, default=ahora)
    # Perfil: idioma y estilo por defecto del docente y del alumnado de sus grupos (None = el del servidor).
    idioma: Mapped[str | None] = mapped_column(String(8), nullable=True)
    estilo_base: Mapped[str | None] = mapped_column(String(10), nullable=True)
    estilo_color: Mapped[str | None] = mapped_column(String(10), nullable=True)

    grupos: Mapped[list["Grupo"]] = relationship(back_populates="docente")
    centro: Mapped[Centro | None] = relationship()


class Grupo(Base):
    """Una clase o grupo de alumnos, gestionado por un docente."""

    __tablename__ = NombreTabla("grupos", None)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    nombre: Mapped[str] = mapped_column(String(120))
    docente_id: Mapped[int] = mapped_column(ForeignKey("usuarios.id"))
    codigo: Mapped[str] = mapped_column(String(16), unique=True)
    centro_id: Mapped[int] = mapped_column(ForeignKey("centros.id"), index=True)
    activo: Mapped[bool] = mapped_column(Boolean, default=True)
    creado: Mapped[datetime] = mapped_column(DateTime, default=ahora)

    docente: Mapped[Usuario] = relationship(back_populates="grupos")
    centro: Mapped[Centro] = relationship()
    proyectos: Mapped[list["Proyecto"]] = relationship(back_populates="grupo")


class Proyecto(Base):
    __tablename__ = NombreTabla("proyectos", None)
    # El nombre es único dentro de su centro (ADR 0015).
    __table_args__ = (UniqueConstraint("centro_id", "nombre_normalizado", name="uq_proyectos_centro_nombre"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    nombre: Mapped[str] = mapped_column(String(80))
    nombre_normalizado: Mapped[str] = mapped_column(String(80), index=True)
    centro_id: Mapped[int] = mapped_column(ForeignKey("centros.id"), index=True)
    clave_hash: Mapped[str] = mapped_column(String(255))
    tipo: Mapped[str] = mapped_column(String(16))
    grupo_id: Mapped[int | None] = mapped_column(ForeignKey("grupos.id"), nullable=True)
    creado_por: Mapped[str] = mapped_column(String(16), default="docente")
    archivado: Mapped[bool] = mapped_column(Boolean, default=False)
    # Cuándo se archivó (para la caducidad: se borra a los N días de archivarse).
    archivado_el: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    creado: Mapped[datetime] = mapped_column(DateTime, default=ahora)
    actualizado: Mapped[datetime] = mapped_column(DateTime, default=ahora, onupdate=ahora)
    ultimo_acceso: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    # Cuota de disco del proyecto en MB. Vacía: se usa la de config.toml.
    cuota_mb: Mapped[int | None] = mapped_column(Integer, nullable=True)
    # Proyectos de números: nombre de cada columna. Lo fija la primera fila que se añade.
    columnas: Mapped[list | None] = mapped_column(JSON, nullable=True)

    grupo: Mapped[Grupo | None] = relationship(back_populates="proyectos")
    centro: Mapped[Centro] = relationship()


class Sesion(Base):
    """Sesión iniciada por un usuario (docente/admin) o en un proyecto (alumnado).

    Solo se guarda la huella SHA-256 del token; el token va en una cookie HttpOnly.
    """

    __tablename__ = NombreTabla("sesiones", None)

    token_hash: Mapped[str] = mapped_column(String(64), primary_key=True)
    usuario_id: Mapped[int | None] = mapped_column(ForeignKey("usuarios.id", ondelete="CASCADE"), nullable=True)
    proyecto_id: Mapped[int | None] = mapped_column(ForeignKey("proyectos.id", ondelete="CASCADE"), nullable=True)
    creada: Mapped[datetime] = mapped_column(DateTime, default=ahora)
    expira: Mapped[datetime] = mapped_column(DateTime)
    ip: Mapped[str] = mapped_column(String(45), default="")


class IntentoAcceso(Base):
    __tablename__ = NombreTabla("intentos_acceso", None)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    identidad: Mapped[str] = mapped_column(String(120), index=True)
    ip: Mapped[str] = mapped_column(String(45), index=True)
    momento: Mapped[datetime] = mapped_column(DateTime, default=ahora, index=True)
    exito: Mapped[bool] = mapped_column(Boolean, default=False)


class Clase(Base):
    """Una etiqueta del proyecto (p. ej. «perro»). Los ejemplos se guardan en
    datos/<id de la clase>/, así que renombrar no mueve archivos."""

    __tablename__ = NombreTabla("clases", None)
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

    __tablename__ = NombreTabla("muestras", None)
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


# --- Fase 3: módulos, cola de trabajos y registro de modelos -------------------------------

ESTADOS_ACTIVOS = ("en_cola", "ejecutando", "pausando", "pausado", "cancelando")
ESTADOS_EN_MARCHA = ("ejecutando", "pausando", "cancelando")
ESTADOS_FINALES = ("terminado", "cancelado", "fallido")


class Modulo(Base):
    """Módulo de algoritmo instalado. El código y el manifiesto están en su carpeta."""

    __tablename__ = NombreTabla("modulos", None)

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    version: Mapped[str] = mapped_column(String(32), default="")
    ruta: Mapped[str] = mapped_column(String(500), default="")
    integrado: Mapped[bool] = mapped_column(Boolean, default=False)
    habilitado: Mapped[bool] = mapped_column(Boolean, default=False)
    # sin_probar, probando, correcto, fallido
    prueba: Mapped[str] = mapped_column(String(16), default="sin_probar")
    prueba_mensaje: Mapped[str] = mapped_column(Text, default="")
    probado: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    instalado: Mapped[datetime] = mapped_column(DateTime, default=ahora)


class Trabajo(Base):
    """Un trabajo de la cola: entrenar un modelo o probar un módulo."""

    __tablename__ = NombreTabla("trabajos", None)
    __table_args__ = (Index("ix_trabajos_estado", "estado", "prioridad", "creado"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    tipo: Mapped[str] = mapped_column(String(16), default="entrenar")  # entrenar | probar_modulo
    proyecto_id: Mapped[int | None] = mapped_column(ForeignKey("proyectos.id", ondelete="CASCADE"), nullable=True,
                                                    index=True)
    modulo_id: Mapped[str] = mapped_column(String(64))
    parametros: Mapped[dict] = mapped_column(JSON, default=dict)
    estado: Mapped[str] = mapped_column(String(16), default="en_cola")
    prioridad: Mapped[int] = mapped_column(Integer, default=0)
    num_ejemplos: Mapped[int] = mapped_column(Integer, default=0)
    duracion_estimada: Mapped[float] = mapped_column(Float, default=1.0)
    estimada_bruta: Mapped[float] = mapped_column(Float, default=1.0)
    progreso: Mapped[float] = mapped_column(Float, default=0.0)
    mensaje: Mapped[str] = mapped_column(Text, default="")
    # Segundos de ejecución acumulados en tramos anteriores (antes de una pausa).
    segundos_previos: Mapped[float] = mapped_column(Float, default=0.0)
    con_pausas: Mapped[bool] = mapped_column(Boolean, default=False)
    creado_por: Mapped[str] = mapped_column(String(80), default="")
    creado: Mapped[datetime] = mapped_column(DateTime, default=ahora)
    iniciado: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    tramo_iniciado: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    terminado: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    latido: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    trabajador: Mapped[str] = mapped_column(String(80), default="")
    modelo_id: Mapped[int | None] = mapped_column(Integer, nullable=True)


class Calibracion(Base):
    """Factor que corrige la fórmula de coste de cada módulo con la duración real."""

    __tablename__ = NombreTabla("calibracion", None)

    modulo_id: Mapped[str] = mapped_column(String(64), primary_key=True)
    factor: Mapped[float] = mapped_column(Float, default=1.0)
    muestras: Mapped[int] = mapped_column(Integer, default=0)


class Modelo(Base):
    """Modelo entrenado. Sus archivos están en proyectos/<id>/modelos/<id del modelo>/."""

    __tablename__ = NombreTabla("modelos", None)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    proyecto_id: Mapped[int] = mapped_column(ForeignKey("proyectos.id", ondelete="CASCADE"), index=True)
    trabajo_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    nombre: Mapped[str] = mapped_column(String(80))
    modulo_id: Mapped[str] = mapped_column(String(64))
    modulo_version: Mapped[str] = mapped_column(String(32), default="")
    parametros: Mapped[dict] = mapped_column(JSON, default=dict)
    clases: Mapped[list] = mapped_column(JSON, default=list)  # [{"nombre": ..., "ejemplos": n}]
    metricas: Mapped[dict] = mapped_column(JSON, default=dict)
    destinos: Mapped[list] = mapped_column(JSON, default=list)
    bytes: Mapped[int] = mapped_column(BigInteger, default=0)
    duracion: Mapped[float] = mapped_column(Float, default=0.0)
    notas: Mapped[str] = mapped_column(Text, default="")
    creado_por: Mapped[str] = mapped_column(String(80), default="")
    creado: Mapped[datetime] = mapped_column(DateTime, default=ahora)


class Ajuste(Base):
    """Ajuste que el administrador cambia desde el panel (perfil, cuotas, caducidad, copias...).
    Tiene prioridad sobre config.toml."""

    __tablename__ = NombreTabla("ajustes", None)

    clave: Mapped[str] = mapped_column(String(64), primary_key=True)
    valor: Mapped[dict | list | str | int | float | bool | None] = mapped_column(JSON, nullable=True)
    cambiado: Mapped[datetime] = mapped_column(DateTime, default=ahora, onupdate=ahora)
    cambiado_por: Mapped[str] = mapped_column(String(80), default="")


class Servicio(Base):
    """Señal de vida de los procesos de la plataforma (trabajadores), para el estado del servidor."""

    __tablename__ = NombreTabla("servicios", None)

    nombre: Mapped[str] = mapped_column(String(120), primary_key=True)
    tipo: Mapped[str] = mapped_column(String(32), default="trabajador")
    latido: Mapped[datetime] = mapped_column(DateTime, default=ahora)
    iniciado: Mapped[datetime] = mapped_column(DateTime, default=ahora)
    datos: Mapped[dict] = mapped_column(JSON, default=dict)
