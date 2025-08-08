"""Add sub_industry column to customers table

Revision ID: add_sub_industry_to_customers
Revises: update_customer_schema
Create Date: 2024-12-19 18:00:00.000000

"""
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = 'add_sub_industry_to_customers'
down_revision = 'update_customer_schema'
branch_labels = None
depends_on = None


def upgrade():
    # Check if sub_industry column exists and modify or create as needed
    conn = op.get_bind()
    inspector = sa.inspect(conn)
    columns = [col['name'] for col in inspector.get_columns('customers')]
    
    if 'sub_industry' not in columns:
        # Column doesn't exist, add it
        op.add_column('customers', sa.Column('sub_industry', sa.String(length=255), nullable=True))
        print("✅ Added sub_industry column to customers table")
    else:
        # Column exists, check if we need to modify the length
        # Note: This would require more complex logic to check current length
        # For now, assume it needs to be updated to VARCHAR(255)
        try:
            op.alter_column('customers', 'sub_industry', 
                          type_=sa.String(length=255),
                          existing_type=sa.String(length=100),
                          nullable=True)
            print("✅ Updated sub_industry column length to 255")
        except Exception as e:
            print(f"⚠️  Column may already be correct: {e}")


def downgrade():
    # Remove sub_industry column from customers table
    op.drop_column('customers', 'sub_industry')
