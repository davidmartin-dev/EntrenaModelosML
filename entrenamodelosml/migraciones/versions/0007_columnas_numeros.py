"""Proyectos de tipo «Números»: nombres de las columnas (su número fija la dimensión de cada fila).

Revision ID: 0007
Revises: 0006
"""
from __future__ import annotations

import sqlalchemy as sa
from alembic import op

from entrenamodelosml.migraciones.nombres import t

revision = "0007"
down_revision = "0006"
branch_labels = None
depends_on = None


def upgrade() -> None:
    with op.batch_alter_table(t("proyectos")) as tabla:
        tabla.add_column(sa.Column("columnas", sa.JSON(), nullable=True))


def downgrade() -> None:
    with op.batch_alter_table(t("proyectos")) as tabla:
        tabla.drop_column("columnas")
