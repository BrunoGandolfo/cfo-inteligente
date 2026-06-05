"""create fragmentos_juridicos

Revision ID: b7c9d2e4f6a8
Revises: 9b6f0c2d1a3e
Create Date: 2026-06-05 00:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from pgvector.sqlalchemy import Vector
from sqlalchemy.dialects import postgresql


# revision identifiers, used by Alembic.
revision: str = "b7c9d2e4f6a8"
down_revision: Union[str, None] = "9b6f0c2d1a3e"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


FUENTE_ENUM = postgresql.ENUM(
    "NORMATIVA",
    "JURISPRUDENCIA",
    "DOCTRINA",
    "CASO",
    name="fragmento_juridico_fuente",
    create_type=False,
)


def upgrade() -> None:
    op.execute("CREATE EXTENSION IF NOT EXISTS vector")
    op.execute(
        """
        DO $$
        BEGIN
            IF NOT EXISTS (
                SELECT 1
                FROM pg_type
                WHERE typname = 'fragmento_juridico_fuente'
            ) THEN
                CREATE TYPE fragmento_juridico_fuente AS ENUM (
                    'NORMATIVA',
                    'JURISPRUDENCIA',
                    'DOCTRINA',
                    'CASO'
                );
            END IF;
        END
        $$;
        """
    )

    op.create_table(
        "fragmentos_juridicos",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("fuente", FUENTE_ENUM, nullable=False),
        sa.Column("documento_origen_id", sa.UUID(), nullable=False),
        sa.Column("orden", sa.Integer(), nullable=False),
        sa.Column("texto", sa.Text(), nullable=False),
        sa.Column("texto_contextualizado", sa.Text(), nullable=True),
        sa.Column("embedding", Vector(768), nullable=True),
        sa.Column(
            "documento_tsv",
            postgresql.TSVECTOR(),
            sa.Computed(
                "to_tsvector('spanish', coalesce(texto_contextualizado, texto, ''))",
                persisted=True,
            ),
            nullable=True,
        ),
        sa.Column("metadata_cita", postgresql.JSONB(), server_default=sa.text("'{}'::jsonb"), nullable=False),
        sa.Column("hash_fragmento", sa.String(length=64), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("deleted_at", sa.DateTime(timezone=True), nullable=True),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("hash_fragmento", name="uq_fragmentos_juridicos_hash_fragmento"),
        if_not_exists=True,
    )
    op.create_index(
        "ix_fragmentos_juridicos_documento_tsv_gin",
        "fragmentos_juridicos",
        ["documento_tsv"],
        unique=False,
        postgresql_using="gin",
        if_not_exists=True,
    )
    op.create_index(
        "ix_fragmentos_juridicos_fuente_documento",
        "fragmentos_juridicos",
        ["fuente", "documento_origen_id"],
        unique=False,
        if_not_exists=True,
    )


def downgrade() -> None:
    op.drop_index(
        "ix_fragmentos_juridicos_fuente_documento",
        table_name="fragmentos_juridicos",
        if_exists=True,
    )
    op.drop_index(
        "ix_fragmentos_juridicos_documento_tsv_gin",
        table_name="fragmentos_juridicos",
        if_exists=True,
    )
    op.drop_table("fragmentos_juridicos", if_exists=True)
    FUENTE_ENUM.drop(op.get_bind(), checkfirst=True)
