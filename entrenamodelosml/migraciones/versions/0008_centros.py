"""Varios centros en una instalación (2.0, fase 6): tabla de centros, centro de cada cuenta, grupo y
proyecto, y nombre de proyecto único dentro de su centro. Todo lo que existe pasa al «Centro por
defecto».

Revision ID: 0008
Revises: 0007
"""
from __future__ import annotations

from datetime import datetime, timezone

import sqlalchemy as sa
from alembic import op

revision = "0008"
down_revision = "0007"
branch_labels = None
depends_on = None

NOMBRE_POR_DEFECTO = "Centro por defecto"


def upgrade() -> None:
    centros = op.create_table(
        "centros",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("nombre", sa.String(120), nullable=False),
        sa.Column("activo", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("ajustes", sa.JSON(), nullable=True),
        sa.Column("creado", sa.DateTime(), nullable=False),
    )
    # Una instalación nueva no tiene filas: el centro se crea con el primer administrador, y así la
    # base de datos sigue «vacía» para restaurar una copia o migrar a MySQL.
    conexion = op.get_bind()
    hay_datos = any(conexion.execute(sa.text(f"SELECT COUNT(*) FROM {t}")).scalar()
                    for t in ("usuarios", "grupos", "proyectos"))
    if hay_datos:
        ahora = datetime.now(timezone.utc).replace(tzinfo=None)
        op.bulk_insert(centros, [{"id": 1, "nombre": NOMBRE_POR_DEFECTO, "activo": True, "ajustes": {},
                                  "creado": ahora}])

    for tabla in ("usuarios", "grupos", "proyectos"):
        with op.batch_alter_table(tabla) as t:
            t.add_column(sa.Column("centro_id", sa.Integer(), nullable=True))
        op.execute(f"UPDATE {tabla} SET centro_id = 1")
        with op.batch_alter_table(tabla) as t:
            if tabla != "usuarios":
                t.alter_column("centro_id", existing_type=sa.Integer(), nullable=False)
            t.create_foreign_key(f"fk_{tabla}_centro", "centros", ["centro_id"], ["id"])
            t.create_index(f"ix_{tabla}_centro_id", ["centro_id"])
    with op.batch_alter_table("proyectos") as t:
        t.drop_constraint("uq_proyectos_nombre", type_="unique")
        t.create_unique_constraint("uq_proyectos_centro_nombre", ["centro_id", "nombre_normalizado"])
        t.create_index("ix_proyectos_nombre_normalizado", ["nombre_normalizado"])


def downgrade() -> None:
    with op.batch_alter_table("proyectos") as t:
        t.drop_index("ix_proyectos_nombre_normalizado")
        t.drop_constraint("uq_proyectos_centro_nombre", type_="unique")
        t.create_unique_constraint("uq_proyectos_nombre", ["nombre_normalizado"])
    for tabla in ("proyectos", "grupos", "usuarios"):
        with op.batch_alter_table(tabla) as t:
            t.drop_index(f"ix_{tabla}_centro_id")
            t.drop_constraint(f"fk_{tabla}_centro", type_="foreignkey")
            t.drop_column("centro_id")
    op.drop_table("centros")
