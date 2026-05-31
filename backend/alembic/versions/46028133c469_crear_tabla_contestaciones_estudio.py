"""crear tabla contestaciones_estudio

Revision ID: 46028133c469
Revises: d4e5f6a7b8c9
Create Date: 2026-05-29 20:18:11.307745

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy import inspect


# revision identifiers, used by Alembic.
revision: str = '46028133c469'
down_revision: Union[str, None] = 'd4e5f6a7b8c9'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    bind = op.get_bind()

    # Garantizar la extensión pgvector (idempotente).
    bind.execute(sa.text("CREATE EXTENSION IF NOT EXISTS vector"))

    inspector = inspect(bind)
    if inspector.has_table("contestaciones_estudio"):
        return

    bind.execute(sa.text(
        """
        CREATE TABLE contestaciones_estudio (
            id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
            expediente_anio SMALLINT NOT NULL,
            expediente_sede SMALLINT NOT NULL,
            expediente_numero INTEGER NOT NULL,
            pdf_path VARCHAR(500),
            denuncia_texto TEXT,
            contestacion_texto TEXT,
            informe_juridico_texto TEXT,
            resultado_obtenido VARCHAR(50),
            tipo_caso VARCHAR(100),
            articulos_invocados VARCHAR[],
            precedentes_citados VARCHAR[],
            cliente_defendido VARCHAR(200),
            abogado_firmante VARCHAR(200),
            fecha_contestacion DATE,
            embedding_denuncia vector(768),
            embedding_contestacion vector(768),
            created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
            updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
            deleted_at TIMESTAMPTZ,
            CONSTRAINT uq_contestaciones_estudio_expediente
                UNIQUE (expediente_anio, expediente_sede, expediente_numero)
        )
        """
    ))


def downgrade() -> None:
    op.execute("DROP TABLE IF EXISTS contestaciones_estudio")
