"""Perfil del docente: idioma y estilo visual por defecto (también para el alumnado de sus grupos).

Revision ID: 0006
Revises: 0005
"""
from __future__ import annotations

import sqlalchemy as sa
from alembic import op

from entrenamodelosml.migraciones.nombres import t

revision = "0006"
down_revision = "0005"
branch_labels = None
depends_on = None


def upgrade() -> None:
    with op.batch_alter_table(t("usuarios")) as tabla:
        tabla.add_column(sa.Column("idioma", sa.String(8), nullable=True))
        tabla.add_column(sa.Column("estilo_base", sa.String(10), nullable=True))
        tabla.add_column(sa.Column("estilo_color", sa.String(10), nullable=True))


def downgrade() -> None:
    with op.batch_alter_table(t("usuarios")) as tabla:
        tabla.drop_column("estilo_color")
        tabla.drop_column("estilo_base")
        tabla.drop_column("idioma")
