"""Merge migration heads

Revision ID: 7f65ccfdd37c
Revises: 001, add_customer_hierarchy_denorm
Create Date: 2025-10-01 15:01:55.577718

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '7f65ccfdd37c'
down_revision = ('001', 'add_customer_hierarchy_denorm')
branch_labels = None
depends_on = None


def upgrade() -> None:
    pass


def downgrade() -> None:
    pass
