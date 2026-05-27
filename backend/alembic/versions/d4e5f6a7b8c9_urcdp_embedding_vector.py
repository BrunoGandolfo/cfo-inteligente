"""urcdp_embedding_vector

Agrega columna embedding vector(768) a resoluciones_urcdp.

Requiere la extensión pgvector instalada en la BD.

Revision ID: d4e5f6a7b8c9
Revises: a1b2c3d4e5f7
Create Date: 2026-05-27 00:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy import inspect


revision: str = "d4e5f6a7b8c9"
down_revision: Union[str, None] = "a1b2c3d4e5f7"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def _columna_existe(inspector, tabla: str, columna: str) -> bool:
    return any(c["name"] == columna for c in inspector.get_columns(tabla))


def upgrade() -> None:
    bind = op.get_bind()

    # Garantizar la extensión pgvector (idempotente).
    bind.execute(sa.text("CREATE EXTENSION IF NOT EXISTS vector"))

    inspector = inspect(bind)
    if not inspector.has_table("resoluciones_urcdp"):
        return

    if not _columna_existe(inspector, "resoluciones_urcdp", "embedding"):
        bind.execute(sa.text(
            "ALTER TABLE resoluciones_urcdp ADD COLUMN embedding vector(768)"
        ))


def downgrade() -> None:
    bind = op.get_bind()
    inspector = inspect(bind)
    if not inspector.has_table("resoluciones_urcdp"):
        return
    if _columna_existe(inspector, "resoluciones_urcdp", "embedding"):
        bind.execute(sa.text(
            "ALTER TABLE resoluciones_urcdp DROP COLUMN embedding"
        ))
