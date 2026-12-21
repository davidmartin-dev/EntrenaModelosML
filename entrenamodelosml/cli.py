"""Órdenes de administración: `entrenamodelosml <orden>`.

  bd-actualizar          aplica las migraciones pendientes
  crear-admin USUARIO    crea un administrador (pide la contraseña)
  servir                 arranca el servidor web (desarrollo)
"""

from __future__ import annotations

import argparse
import getpass
import sys

from sqlalchemy import select

from .config import cargar
from .db import actualizar_esquema, crear_motor, fabrica_sesiones
from .modelos import Usuario
from .seguridad import cifrar_clave


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="entrenamodelosml")
    ap.add_argument("--config", help="ruta de config.toml")
    sub = ap.add_subparsers(dest="orden", required=True)
    sub.add_parser("bd-actualizar")
    ca = sub.add_parser("crear-admin")
    ca.add_argument("usuario")
    ca.add_argument("--nombre", default="")
    sv = sub.add_parser("servir")
    sv.add_argument("--host", default="127.0.0.1")
    sv.add_argument("--puerto", type=int, default=8000)
    a = ap.parse_args(argv)
    cfg = cargar(a.config)
    cfg.datos.mkdir(parents=True, exist_ok=True)

    if a.orden == "bd-actualizar":
        actualizar_esquema(cfg.url_bd)
        print("Base de datos actualizada.")
    elif a.orden == "crear-admin":
        actualizar_esquema(cfg.url_bd)
        clave = getpass.getpass("Contraseña (mínimo 8 caracteres): ")
        if len(clave) < 8 or clave != getpass.getpass("Repite la contraseña: "):
            print("Las contraseñas no coinciden o son demasiado cortas.", file=sys.stderr)
            return 1
        with fabrica_sesiones(crear_motor(cfg.url_bd))() as s:
            if s.scalar(select(Usuario).where(Usuario.usuario == a.usuario.lower())):
                print("Ese usuario ya existe.", file=sys.stderr)
                return 1
            s.add(Usuario(usuario=a.usuario.lower(), nombre=a.nombre, clave_hash=cifrar_clave(clave), rol="admin"))
            s.commit()
        print(f"Administrador {a.usuario} creado.")
    elif a.orden == "servir":
        import uvicorn

        from .principal import crear_app
        uvicorn.run(crear_app(cfg), host=a.host, port=a.puerto, proxy_headers=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
