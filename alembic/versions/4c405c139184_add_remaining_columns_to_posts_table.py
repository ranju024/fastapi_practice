"""add remaining columns to posts table

Revision ID: 4c405c139184
Revises: f79a0be67f5c
Create Date: 2026-04-24 15:41:41.809519

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '4c405c139184'
down_revision: Union[str, Sequence[str], None] = 'f79a0be67f5c'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.add_column('posts', sa.Column('published', sa.Boolean(), nullable=False, server_default='TRUE'), )
    op.add_column('posts', sa.Column('created_at', sa.TIMESTAMP(timezone=True), nullable=False, server_default=sa.text('NOW()')), )
    pass


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_column('posts', "published")
    op.drop_column('posts', "created_at")
    pass
