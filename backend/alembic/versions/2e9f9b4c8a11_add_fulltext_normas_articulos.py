"""add_fulltext_normas_articulos

Revision ID: 2e9f9b4c8a11
Revises: fb490083a709
Create Date: 2026-04-25 00:00:00.000000

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


# revision identifiers, used by Alembic.
revision: str = "2e9f9b4c8a11"
down_revision: Union[str, None] = "fb490083a709"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


_VECTOR_EXPR = """
    setweight(to_tsvector('spanish', coalesce(%(prefix)stitulo, '')), 'A') ||
    setweight(to_tsvector('spanish', coalesce(%(prefix)stexto, '')), 'B') ||
    setweight(to_tsvector('spanish', coalesce(%(prefix)snotas, '')), 'C') ||
    setweight(to_tsvector('spanish', coalesce(%(prefix)sindexacion, '')), 'C') ||
    setweight(to_tsvector('spanish', coalesce(%(prefix)sreferencias, '')), 'D')
"""


def upgrade() -> None:
    op.add_column(
        "normas_articulos",
        sa.Column("documento_tsv", postgresql.TSVECTOR(), nullable=True),
    )

    op.execute(
        f"""
        CREATE OR REPLACE FUNCTION actualizar_normas_articulos_documento_tsv()
        RETURNS trigger
        LANGUAGE plpgsql
        AS $$
        BEGIN
            NEW.documento_tsv := {_VECTOR_EXPR % {"prefix": "NEW."}};
            RETURN NEW;
        END;
        $$;
        """
    )

    op.execute(
        f"""
        UPDATE normas_articulos
        SET documento_tsv = {_VECTOR_EXPR % {"prefix": ""}};
        """
    )

    op.execute(
        """
        DROP TRIGGER IF EXISTS trg_normas_articulos_documento_tsv_update
        ON normas_articulos;
        """
    )

    op.execute(
        """
        CREATE TRIGGER trg_normas_articulos_documento_tsv_update
        BEFORE INSERT OR UPDATE OF titulo, texto, notas, indexacion, referencias
        ON normas_articulos
        FOR EACH ROW
        EXECUTE FUNCTION actualizar_normas_articulos_documento_tsv();
        """
    )

    op.execute(
        """
        CREATE INDEX IF NOT EXISTS ix_normas_articulos_documento_tsv_gin
        ON normas_articulos
        USING GIN (documento_tsv);
        """
    )


def downgrade() -> None:
    op.execute(
        """
        DROP INDEX IF EXISTS ix_normas_articulos_documento_tsv_gin;
        """
    )
    op.execute(
        """
        DROP TRIGGER IF EXISTS trg_normas_articulos_documento_tsv_update
        ON normas_articulos;
        """
    )
    op.execute(
        """
        DROP FUNCTION IF EXISTS actualizar_normas_articulos_documento_tsv();
        """
    )
    op.drop_column("normas_articulos", "documento_tsv")
