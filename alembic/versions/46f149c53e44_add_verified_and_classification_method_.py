"""Add verified and classification_method to customers

Revision ID: 46f149c53e44
Revises: add_genai_scorecard
Create Date: 2025-10-02 19:07:30.038476

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '46f149c53e44'
down_revision = 'add_genai_scorecard'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Add verified flag for manual customer confirmation
    op.add_column('customers', sa.Column('verified', sa.Boolean(), nullable=False, server_default=sa.text('false')))
    
    # Add classification_method string field for tracking how customer was classified
    op.add_column('customers', sa.Column('classification_method', sa.String(length=50), nullable=True))


def downgrade() -> None:
    # Remove the columns in reverse order
    op.drop_column('customers', 'classification_method')
    op.drop_column('customers', 'verified')
