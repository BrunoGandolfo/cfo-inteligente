"""add hnsw index to fragmentos_juridicos

Revision ID: d2e4f6a8b9c0
Revises: c8d0e2f4a6b9
Create Date: 2026-06-05 00:00:00.000000

"""
from typing import Sequence, Union

from alembic import op


# revision identifiers, used by Alembic.
revision: str = "d2e4f6a8b9c0"
down_revision: Union[str, None] = "c8d0e2f4a6b9"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute("CREATE EXTENSION IF NOT EXISTS vector")
    op.execute(
        """
        CREATE INDEX IF NOT EXISTS ix_fragmentos_juridicos_embedding_hnsw
        ON fragmentos_juridicos
        USING hnsw (embedding vector_cosine_ops)
        WHERE embedding IS NOT NULL
        """
    )


def downgrade() -> None:
    op.execute("DROP INDEX IF EXISTS ix_fragmentos_juridicos_embedding_hnsw")
