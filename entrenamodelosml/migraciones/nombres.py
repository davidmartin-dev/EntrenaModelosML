"""Nombres de tabla para las migraciones.

Las migraciones no pasan por los modelos, así que el prefijo de las tablas se pone aquí:
`op.create_table(t("cosas"), ..., **MYSQL)`, `sa.ForeignKeyConstraint(["cosa_id"], [t("cosas.id")])`.
"""

from __future__ import annotations

from alembic import context

# Una base de datos preparada por otra persona puede tener otro juego de caracteres por defecto (latin1).
MYSQL = {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4", "mysql_collate": "utf8mb4_unicode_ci",
         "mariadb_engine": "InnoDB", "mariadb_charset": "utf8mb4", "mariadb_collate": "utf8mb4_unicode_ci"}


def t(nombre: str) -> str:
    """Nombre real de una tabla (o de «tabla.columna»), con el prefijo de esta instalación."""
    return context.config.attributes.get("prefijo", "") + nombre
