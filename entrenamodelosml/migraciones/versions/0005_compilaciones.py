"""compilaciones y servicios

Revisión: 0005
Anterior: 0004
Fecha: 2026-12-22 00:20:00
"""
from alembic import op
import sqlalchemy as sa


revision = '0005'
down_revision = '0004'
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table('compilaciones',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('proyecto_id', sa.Integer(), nullable=False),
    sa.Column('modelo_id', sa.Integer(), nullable=True),
    sa.Column('modelo_nombre', sa.String(length=120), nullable=False),
    sa.Column('destino', sa.String(length=32), nullable=False),
    sa.Column('placa', sa.String(length=120), nullable=False),
    sa.Column('fqbn', sa.String(length=255), nullable=False),
    sa.Column('requisitos', sa.JSON(), nullable=False),
    sa.Column('estado', sa.String(length=16), nullable=False),
    sa.Column('resumen', sa.Text(), nullable=False),
    sa.Column('informe', sa.Text(), nullable=False),
    sa.Column('idioma', sa.String(length=8), nullable=False),
    sa.Column('creado_por', sa.String(length=80), nullable=False),
    sa.Column('creado', sa.DateTime(), nullable=False),
    sa.Column('iniciado', sa.DateTime(), nullable=True),
    sa.Column('terminado', sa.DateTime(), nullable=True),
    sa.Column('latido', sa.DateTime(), nullable=True),
    sa.Column('compilador', sa.String(length=80), nullable=False),
    sa.ForeignKeyConstraint(['proyecto_id'], ['proyectos.id'], ondelete='CASCADE'),
    sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_compilaciones_estado', 'compilaciones', ['estado', 'creado'], unique=False)
    op.create_index(op.f('ix_compilaciones_proyecto_id'), 'compilaciones', ['proyecto_id'], unique=False)
    op.create_table('servicios',
    sa.Column('nombre', sa.String(length=80), nullable=False),
    sa.Column('tipo', sa.String(length=32), nullable=False),
    sa.Column('latido', sa.DateTime(), nullable=False),
    sa.Column('datos', sa.JSON(), nullable=False),
    sa.PrimaryKeyConstraint('nombre')
    )


def downgrade() -> None:
    op.drop_table('servicios')
    op.drop_index(op.f('ix_compilaciones_proyecto_id'), table_name='compilaciones')
    op.drop_index('ix_compilaciones_estado', table_name='compilaciones')
    op.drop_table('compilaciones')
