"""crear tablas doctrina_obras y doctrina_fragmentos

Revision ID: 9b6f0c2d1a3e
Revises: 46028133c469
Create Date: 2026-06-04 00:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from pgvector.sqlalchemy import Vector
from sqlalchemy.dialects import postgresql


# revision identifiers, used by Alembic.
revision: str = '9b6f0c2d1a3e'
down_revision: Union[str, None] = '46028133c469'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute("CREATE EXTENSION IF NOT EXISTS vector")

    op.create_table(
        'doctrina_obras',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('titulo', sa.Text(), nullable=False),
        sa.Column('autor', sa.String(length=500), nullable=True),
        sa.Column('editorial', sa.String(length=300), nullable=True),
        sa.Column('edicion', sa.String(length=100), nullable=True),
        sa.Column('anio', sa.SmallInteger(), nullable=True),
        sa.Column('isbn', sa.String(length=20), nullable=True),
        sa.Column('materias', postgresql.ARRAY(sa.String()), nullable=True),
        sa.Column('pdf_path', sa.String(length=500), nullable=True),
        sa.Column('num_paginas', sa.Integer(), nullable=True),
        sa.Column('idioma', sa.String(length=20), server_default='es', nullable=True),
        sa.Column('clasificado_por_ia', sa.Boolean(), server_default=sa.text('false'), nullable=False),
        sa.Column('confianza_metadata', sa.String(length=20), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('deleted_at', sa.DateTime(timezone=True), nullable=True),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('pdf_path'),
    )

    op.create_table(
        'doctrina_fragmentos',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('obra_id', sa.UUID(), nullable=False),
        sa.Column('texto', sa.Text(), nullable=False),
        sa.Column('pagina_inicio', sa.Integer(), nullable=True),
        sa.Column('pagina_fin', sa.Integer(), nullable=True),
        sa.Column('orden', sa.Integer(), nullable=False),
        sa.Column('materias', postgresql.ARRAY(sa.String()), nullable=True),
        sa.Column('embedding', Vector(768), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('deleted_at', sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(['obra_id'], ['doctrina_obras.id']),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('obra_id', 'orden', name='uq_doctrina_fragmentos_obra_orden'),
    )
    op.create_index(
        'ix_doctrina_fragmentos_obra_id',
        'doctrina_fragmentos',
        ['obra_id'],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index('ix_doctrina_fragmentos_obra_id', table_name='doctrina_fragmentos')
    op.drop_table('doctrina_fragmentos')
    op.drop_table('doctrina_obras')
