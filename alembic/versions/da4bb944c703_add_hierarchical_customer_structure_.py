"""Add hierarchical customer structure with parent_customer_id

Revision ID: da4bb944c703
Revises: 
Create Date: 2025-08-06 19:13:46.417474

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = 'da4bb944c703'
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Add parent_customer_id column to customers table
    op.add_column('customers', sa.Column('parent_customer_id', sa.Integer(), nullable=True))
    
    # Add foreign key constraint
    op.create_foreign_key(
        'fk_customers_parent_customer_id_customers',
        'customers', 'customers',
        ['parent_customer_id'], ['id']
    )


def downgrade() -> None:
    # Remove foreign key constraint
    op.drop_constraint('fk_customers_parent_customer_id_customers', 'customers', type_='foreignkey')
    
    # Remove parent_customer_id column
    op.drop_column('customers', 'parent_customer_id')
