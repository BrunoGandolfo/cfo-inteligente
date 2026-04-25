"""merge fulltext y alias

Revision ID: b311e328bc3a
Revises: 2e9f9b4c8a11, 1d2f3a4b5c6d
Create Date: 2026-04-25 11:28:37.723799

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'b311e328bc3a'
down_revision: Union[str, None] = ('2e9f9b4c8a11', '1d2f3a4b5c6d')
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    pass


def downgrade() -> None:
    pass
