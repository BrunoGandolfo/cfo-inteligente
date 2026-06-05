"""drop legacy leyes table

Revision ID: c8d0e2f4a6b9
Revises: b7c9d2e4f6a8
Create Date: 2026-06-05 00:00:00.000000

"""
from typing import Sequence, Union

from alembic import op


# revision identifiers, used by Alembic.
revision: str = "c8d0e2f4a6b9"
down_revision: Union[str, None] = "b7c9d2e4f6a8"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute("DROP TABLE IF EXISTS leyes CASCADE")


def downgrade() -> None:
    pass
