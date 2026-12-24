"""administración: ajustes, servicios y fecha de archivo de los proyectos

Revisión: 0005
Anterior: 0004
Fecha: 2026-12-22 01:50:00
"""
from alembic import op
import sqlalchemy as sa

from entrenamodelosml.migraciones.nombres import MYSQL, t


revision = '0005'
down_revision = '0004'
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(t('ajustes'),
    sa.Column('clave', sa.String(length=64), nullable=False),
    sa.Column('valor', sa.JSON(), nullable=True),
    sa.Column('cambiado', sa.DateTime(), nullable=False),
    sa.Column('cambiado_por', sa.String(length=80), nullable=False),
    sa.PrimaryKeyConstraint('clave'),
    **MYSQL,
    )
    op.create_table(t('servicios'),
    sa.Column('nombre', sa.String(length=120), nullable=False),
    sa.Column('tipo', sa.String(length=32), nullable=False),
    sa.Column('latido', sa.DateTime(), nullable=False),
    sa.Column('iniciado', sa.DateTime(), nullable=False),
    sa.Column('datos', sa.JSON(), nullable=False),
    sa.PrimaryKeyConstraint('nombre'),
    **MYSQL,
    )
    with op.batch_alter_table(t('proyectos')) as b:
        b.add_column(sa.Column('archivado_el', sa.DateTime(), nullable=True))
    # Los proyectos ya archivados cuentan desde hoy.
    op.execute(f"UPDATE {t('proyectos')} SET archivado_el = CURRENT_TIMESTAMP WHERE archivado = 1")


def downgrade() -> None:
    with op.batch_alter_table(t('proyectos')) as b:
        b.drop_column('archivado_el')
    op.drop_table(t('servicios'))
    op.drop_table(t('ajustes'))
