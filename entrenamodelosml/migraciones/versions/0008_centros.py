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

from entrenamodelosml.migraciones.nombres import MYSQL, t

revision = "0008"
down_revision = "0007"
branch_labels = None
depends_on = None

NOMBRE_POR_DEFECTO = "Centro por defecto"


def upgrade() -> None:
    centros = op.create_table(
        t("centros"),
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("nombre", sa.String(120), nullable=False),
        sa.Column("activo", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("ajustes", sa.JSON(), nullable=True),
        sa.Column("creado", sa.DateTime(), nullable=False),
        **MYSQL,
    )
    # Una instalación nueva no tiene filas: el centro se crea con el primer administrador, y así la
    # base de datos sigue «vacía» para restaurar una copia o migrar a MySQL.
    conexion = op.get_bind()
    hay_datos = any(conexion.execute(sa.text(f"SELECT COUNT(*) FROM {t(n)}")).scalar()
                    for n in ("usuarios", "grupos", "proyectos"))
    if hay_datos:
        ahora = datetime.now(timezone.utc).replace(tzinfo=None)
        op.bulk_insert(centros, [{"id": 1, "nombre": NOMBRE_POR_DEFECTO, "activo": True, "ajustes": {},
                                  "creado": ahora}])

    for tabla in ("usuarios", "grupos", "proyectos"):
        with op.batch_alter_table(t(tabla)) as b:
            b.add_column(sa.Column("centro_id", sa.Integer(), nullable=True))
        op.execute(f"UPDATE {t(tabla)} SET centro_id = 1")
        with op.batch_alter_table(t(tabla)) as b:
            if tabla != "usuarios":
                b.alter_column("centro_id", existing_type=sa.Integer(), nullable=False)
            # MySQL no admite dos claves ajenas con el mismo nombre en una base de datos: también lleva prefijo.
            b.create_foreign_key(t(f"fk_{tabla}_centro"), t("centros"), ["centro_id"], ["id"])
            b.create_index(f"ix_{tabla}_centro_id", ["centro_id"])
    with op.batch_alter_table(t("proyectos")) as b:
        b.drop_constraint("uq_proyectos_nombre", type_="unique")
        b.create_unique_constraint("uq_proyectos_centro_nombre", ["centro_id", "nombre_normalizado"])
        b.create_index("ix_proyectos_nombre_normalizado", ["nombre_normalizado"])


def downgrade() -> None:
    with op.batch_alter_table(t("proyectos")) as b:
        b.drop_index("ix_proyectos_nombre_normalizado")
        b.drop_constraint("uq_proyectos_centro_nombre", type_="unique")
        b.create_unique_constraint("uq_proyectos_nombre", ["nombre_normalizado"])
    for tabla in ("proyectos", "grupos", "usuarios"):
        with op.batch_alter_table(t(tabla)) as b:
            b.drop_index(f"ix_{tabla}_centro_id")
            b.drop_constraint(t(f"fk_{tabla}_centro"), type_="foreignkey")
            b.drop_column("centro_id")
    op.drop_table(t("centros"))
