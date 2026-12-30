"""Esquemas de entrada y salida de la API (Pydantic)."""

from __future__ import annotations

from datetime import datetime
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, StringConstraints

from .almacen import MAX_INSTRUCCIONES

TipoProyecto = Literal["texto", "imagen", "audio", "numeros"]
Rol = Literal["admin", "director", "docente"]
EstiloBase = Literal["sistema", "claro", "oscuro"]
EstiloColor = Literal["monocromo", "color"]
# Los espacios de los extremos se quitan antes de medir: un nombre en blanco no vale.
Nombre = Annotated[str, StringConstraints(strip_whitespace=True)]


class EntradaUsuario(BaseModel):
    usuario: str = Field(min_length=1, max_length=64)
    clave: str = Field(min_length=1, max_length=200)


class EntradaProyecto(BaseModel):
    nombre: str = Field(min_length=1, max_length=80)
    clave: str = Field(min_length=1, max_length=200)


class NuevoAdmin(BaseModel):
    usuario: str = Field(min_length=3, max_length=64, pattern=r"^[A-Za-z0-9._-]+$")
    nombre: str = Field(default="", max_length=120)
    clave: str = Field(min_length=8, max_length=200)


class NuevoDocente(NuevoAdmin):
    rol: Rol = "docente"
    centro_id: int | None = None  # solo el administrador; si falta, su centro


class CambioDocente(BaseModel):
    nombre: str | None = Field(default=None, max_length=120)
    activo: bool | None = None
    rol: Rol | None = None
    clave: str | None = Field(default=None, min_length=8, max_length=200)
    centro_id: int | None = None  # solo el administrador


class NuevoCentro(BaseModel):
    nombre: Nombre = Field(min_length=2, max_length=120)


class CambioCentro(BaseModel):
    nombre: Nombre | None = Field(default=None, min_length=2, max_length=120)
    activo: bool | None = None


class AjustesCentro(BaseModel):
    """Ajustes propios de un centro. None quita el ajuste del centro (vale el de la instalación).
    Las cuotas solo las cambia el administrador; la caducidad, también el director."""
    model_config = ConfigDict(extra="forbid")
    cuota_centro_mb: int | None = Field(default=None, ge=0, le=100_000_000)
    cuota_proyecto_mb: int | None = Field(default=None, ge=10, le=1_000_000)
    caducidad_archivar_dias: int | None = Field(default=None, ge=0, le=3650)
    caducidad_borrar_dias: int | None = Field(default=None, ge=0, le=3650)


class Habilitar(BaseModel):
    habilitado: bool


class CambioPerfil(BaseModel):
    """Preferencias del docente. None deja el valor por defecto del servidor."""
    idioma: str | None = Field(default=None, pattern=r"^[a-z]{2}(-[A-Z]{2})?$")
    estilo_base: EstiloBase | None = None
    estilo_color: EstiloColor | None = None


class CambioClavePropia(BaseModel):
    actual: str
    nueva: str = Field(min_length=8, max_length=200)


class NuevoGrupo(BaseModel):
    nombre: Nombre = Field(min_length=1, max_length=120)
    docente_id: int | None = None  # solo para el administrador


class CambioGrupo(BaseModel):
    nombre: Nombre | None = Field(default=None, min_length=1, max_length=120)
    activo: bool | None = None
    nuevo_codigo: bool = False


# Contraseña de los proyectos nuevos o al cambiarla. Las que ya existen siguen valiendo para entrar.
MIN_CLAVE_PROYECTO = 8


class NuevoProyecto(BaseModel):
    nombre: Nombre = Field(min_length=2, max_length=80)
    clave: str = Field(min_length=MIN_CLAVE_PROYECTO, max_length=200)
    tipo: TipoProyecto


class NuevoProyectoDocente(NuevoProyecto):
    instrucciones: str = Field(default="", max_length=MAX_INSTRUCCIONES)


class Instrucciones(BaseModel):
    texto: str = Field(default="", max_length=MAX_INSTRUCCIONES)


class AltaAlumnado(NuevoProyecto):
    codigo_grupo: str = Field(min_length=4, max_length=16)


class CambioProyecto(BaseModel):
    nombre: Nombre | None = Field(default=None, min_length=2, max_length=80)
    clave: str | None = Field(default=None, min_length=MIN_CLAVE_PROYECTO, max_length=200)
    archivado: bool | None = None
    grupo_id: int | None = None
    cuota_mb: int | None = Field(default=None, ge=0, le=100_000)


class SalidaUsuario(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    usuario: str
    nombre: str
    rol: str
    activo: bool
    creado: datetime
    centro_id: int | None = None
    idioma: str | None = None
    estilo_base: str | None = None
    estilo_color: str | None = None


class SalidaGrupo(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    nombre: str
    codigo: str
    activo: bool
    docente_id: int
    centro_id: int
    creado: datetime
    num_proyectos: int = 0


class SalidaRecursos(BaseModel):
    textos: int = 0
    imagenes: int = 0
    audios: int = 0
    numeros: int = 0
    bytes: int = 0


class SalidaDocente(SalidaUsuario):
    centro_nombre: str | None = None
    num_grupos: int = 0
    num_proyectos: int = 0
    recursos: SalidaRecursos = SalidaRecursos()


class SalidaProyecto(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    nombre: str
    tipo: str
    grupo_id: int | None
    centro_id: int | None = None
    creado_por: str
    archivado: bool
    creado: datetime
    actualizado: datetime
    ultimo_acceso: datetime | None = None
    cuota_mb: int | None = None
    columnas: list[str] | None = None
    tiene_instrucciones: bool = False
    recursos: SalidaRecursos | None = None
    grupo_nombre: str | None = None
    docente: str | None = None
    centro_nombre: str | None = None
    # Preferencias del docente del grupo: el alumnado las usa si no ha elegido otras en su navegador.
    preferencias: dict[str, str | None] | None = None
