"""Errores de la API. El campo `error` es una clave de /locales (p. ej. "error.clave_incorrecta")
que la interfaz traduce al idioma del usuario."""

from __future__ import annotations

from fastapi import HTTPException


class ErrorApi(HTTPException):
    def __init__(self, estado: int, clave: str, **datos):
        super().__init__(status_code=estado, detail={"error": f"error.{clave}", **datos})


def no_autenticado() -> ErrorApi:
    return ErrorApi(401, "no_autenticado")


def prohibido() -> ErrorApi:
    return ErrorApi(403, "prohibido")


def no_encontrado() -> ErrorApi:
    return ErrorApi(404, "no_encontrado")
