"""Contraseñas (Argon2), tokens de sesión y límite de intentos de acceso."""

from __future__ import annotations

import hashlib
import secrets
import unicodedata
from datetime import timedelta

from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerificationError
from sqlalchemy import delete, func, select
from sqlalchemy.orm import Session

from .modelos import IntentoAcceso, ahora

_hasher = PasswordHasher()
# Hash de referencia para gastar el mismo tiempo cuando el usuario no existe.
_HASH_FALSO = _hasher.hash("entrenamodelosml-no-existe")

ALFABETO_CODIGO = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"  # sin 0/O ni 1/I


def cifrar_clave(clave: str) -> str:
    return _hasher.hash(clave)


def comprobar_clave(hash_: str | None, clave: str) -> bool:
    try:
        return _hasher.verify(hash_ or _HASH_FALSO, clave) and hash_ is not None
    except (VerificationError, InvalidHashError):
        return False


def nuevo_token() -> str:
    return secrets.token_urlsafe(32)


def huella(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


def nuevo_codigo_grupo(longitud: int = 6) -> str:
    return "".join(secrets.choice(ALFABETO_CODIGO) for _ in range(longitud))


def normalizar_nombre(nombre: str) -> str:
    """Nombre de proyecto sin mayúsculas, tildes ni espacios repetidos (para comparar)."""
    sin_tildes = "".join(c for c in unicodedata.normalize("NFD", nombre) if unicodedata.category(c) != "Mn")
    return " ".join(sin_tildes.lower().split())


def bloqueado(bd: Session, identidad: str, ip: str, maximo: int, ventana_min: int) -> bool:
    desde = ahora() - timedelta(minutes=ventana_min)
    fallos_identidad = bd.scalar(select(func.count()).select_from(IntentoAcceso).where(
        IntentoAcceso.identidad == identidad, IntentoAcceso.exito.is_(False), IntentoAcceso.momento >= desde))
    # Por IP se permite más margen: en un aula todos salen por la misma IP.
    fallos_ip = bd.scalar(select(func.count()).select_from(IntentoAcceso).where(
        IntentoAcceso.ip == ip, IntentoAcceso.exito.is_(False), IntentoAcceso.momento >= desde))
    return fallos_identidad >= maximo or fallos_ip >= maximo * 10


def registrar_intento(bd: Session, identidad: str, ip: str, exito: bool) -> None:
    bd.add(IntentoAcceso(identidad=identidad, ip=ip, exito=exito))
    # Limpieza de intentos de más de un día.
    bd.execute(delete(IntentoAcceso).where(IntentoAcceso.momento < ahora() - timedelta(days=1)))
