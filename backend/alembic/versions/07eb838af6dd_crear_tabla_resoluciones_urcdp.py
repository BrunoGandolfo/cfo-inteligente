"""crear tabla resoluciones_urcdp

Revision ID: 07eb838af6dd
Revises: b311e328bc3a
Create Date: 2026-04-26 15:01:12.016414

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '07eb838af6dd'
down_revision: Union[str, None] = 'b311e328bc3a'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        'resoluciones_urcdp',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('numero', sa.String(length=50), nullable=True),
        sa.Column('anio', sa.Integer(), nullable=True),
        sa.Column('fecha', sa.Date(), nullable=True),
        sa.Column('tipo', sa.String(length=20), nullable=False),
        sa.Column('subtipo', sa.String(length=50), nullable=True),
        sa.Column('organismo_denunciado', sa.String(length=300), nullable=True),
        sa.Column('tema', sa.String(length=200), nullable=True),
        sa.Column('resultado', sa.String(length=100), nullable=True),
        sa.Column('texto_completo', sa.Text(), nullable=False),
        sa.Column('fuente_url', sa.String(length=500), nullable=True),
        sa.Column('archivo_origen', sa.String(length=200), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('deleted_at', sa.DateTime(timezone=True), nullable=True),
        sa.PrimaryKeyConstraint('id'),
    )


def downgrade() -> None:
    op.drop_table('resoluciones_urcdp')
