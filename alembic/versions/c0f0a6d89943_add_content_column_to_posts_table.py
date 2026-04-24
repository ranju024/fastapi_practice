"""Add content column to posts table

Revision ID: c0f0a6d89943
Revises: f337d1a1b391
Create Date: 2026-04-23 22:22:29.805713

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'c0f0a6d89943'
down_revision: Union[str, Sequence[str], None] = 'f337d1a1b391'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.add_column('posts', sa.Column('content', sa.String(), nullable=False))
    pass


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_column('posts', 'content')
    pass
