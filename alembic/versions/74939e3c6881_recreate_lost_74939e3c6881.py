"""recreate lost 74939e3c6881

Revision ID: 74939e3c6881
Revises: 74939e3c6881
Create Date: 2025-10-04 22:27:22.557400

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '74939e3c6881'
down_revision: Union[str, Sequence[str], None] = '101a239c6e01'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    pass


def downgrade() -> None:
    """Downgrade schema."""
    pass
