"""Esquemas de entrada y salida de la API (Pydantic)."""

from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

TipoProyecto = Literal["texto", "imagen", "audio"]
Rol = Literal["admin", "docente"]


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


class CambioDocente(BaseModel):
    nombre: str | None = Field(default=None, max_length=120)
    activo: bool | None = None
    rol: Rol | None = None
    clave: str | None = Field(default=None, min_length=8, max_length=200)


class CambioClavePropia(BaseModel):
    actual: str
    nueva: str = Field(min_length=8, max_length=200)


class NuevoGrupo(BaseModel):
    nombre: str = Field(min_length=1, max_length=120)
    docente_id: int | None = None  # solo para el administrador


class CambioGrupo(BaseModel):
    nombre: str | None = Field(default=None, min_length=1, max_length=120)
    activo: bool | None = None
    nuevo_codigo: bool = False


class NuevoProyecto(BaseModel):
    nombre: str = Field(min_length=2, max_length=80)
    clave: str = Field(min_length=4, max_length=200)
    tipo: TipoProyecto


class AltaAlumnado(NuevoProyecto):
    codigo_grupo: str = Field(min_length=4, max_length=16)


class CambioProyecto(BaseModel):
    nombre: str | None = Field(default=None, min_length=2, max_length=80)
    clave: str | None = Field(default=None, min_length=4, max_length=200)
    archivado: bool | None = None
    grupo_id: int | None = None


class SalidaUsuario(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    usuario: str
    nombre: str
    rol: str
    activo: bool
    creado: datetime


class SalidaGrupo(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    nombre: str
    codigo: str
    activo: bool
    docente_id: int
    creado: datetime
    num_proyectos: int = 0


class SalidaProyecto(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    nombre: str
    tipo: str
    grupo_id: int | None
    creado_por: str
    archivado: bool
    creado: datetime
    actualizado: datetime
