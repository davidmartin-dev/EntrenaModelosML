"""Último acceso del alumnado a cada proyecto (panel de seguimiento).

Revision ID: 0002
Revises: 0001
"""
from __future__ import annotations

import sqlalchemy as sa
from alembic import op

from entrenamodelosml.migraciones.nombres import t

revision = "0002"
down_revision = "0001"
branch_labels = None
depends_on = None


def upgrade() -> None:
    with op.batch_alter_table(t("proyectos")) as tabla:
        tabla.add_column(sa.Column("ultimo_acceso", sa.DateTime(), nullable=True))


def downgrade() -> None:
    with op.batch_alter_table(t("proyectos")) as tabla:
        tabla.drop_column("ultimo_acceso")
