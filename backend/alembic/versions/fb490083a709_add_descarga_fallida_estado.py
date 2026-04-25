"""add_descarga_fallida_estado

Revision ID: fb490083a709
Revises: a1f2b3c4d5e6
Create Date: 2026-04-24 16:44:36.688099

"""
from typing import Sequence, Union

# revision identifiers, used by Alembic.
revision: str = 'fb490083a709'
down_revision: Union[str, None] = 'a1f2b3c4d5e6'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # `normas.descarga_estado` ya esta almacenado como VARCHAR(20) en PostgreSQL.
    # Agregar el valor logico `descarga_fallida` no requiere cambio estructural;
    # esta revision existe para versionar explicitamente la ampliacion del dominio.
    pass


def downgrade() -> None:
    # No hay cambio de esquema para revertir. Remover el valor documentado
    # requeriria limpieza de datos a nivel aplicacion, no una migracion DDL.
    pass
