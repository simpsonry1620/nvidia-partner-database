"""update customer schema comprehensive

Revision ID: update_customer_schema
Revises: add_account_manager_system
Create Date: 2024-12-19 17:00:00.000000

"""
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = 'update_customer_schema'
down_revision = 'add_account_manager_system'
branch_labels = None
depends_on = None


def upgrade():
    # Remove company_name column (keeping only name)
    op.drop_column('customers', 'company_name')
    
    # Remove postal_code column (not in new schema)
    op.drop_column('customers', 'postal_code')
    
    # Make email optional (remove unique constraint and allow nulls)
    op.drop_index('ix_customers_email', table_name='customers')
    op.alter_column('customers', 'email',
                    existing_type=sa.String(length=255),
                    nullable=True)
    op.create_index('ix_customers_email', 'customers', ['email'], unique=False)
    
    # Rename annual_revenue to revenue
    op.alter_column('customers', 'annual_revenue',
                    new_column_name='revenue')
    
    # Rename employee_count to employees
    op.alter_column('customers', 'employee_count',
                    new_column_name='employees')
    
    # Add new external system URL columns
    op.add_column('customers', sa.Column('salesforce_url', sa.String(length=500), nullable=True))
    op.add_column('customers', sa.Column('govwin_url', sa.String(length=500), nullable=True))
    op.add_column('customers', sa.Column('usaspending_url', sa.String(length=500), nullable=True))


def downgrade():
    # Add back company_name column
    op.add_column('customers', sa.Column('company_name', sa.String(length=255), nullable=False))
    
    # Add back postal_code column
    op.add_column('customers', sa.Column('postal_code', sa.String(length=20), nullable=True))
    
    # Restore email as required and unique
    op.drop_index('ix_customers_email', table_name='customers')
    op.alter_column('customers', 'email',
                    existing_type=sa.String(length=255),
                    nullable=False)
    op.create_index('ix_customers_email', 'customers', ['email'], unique=True)
    
    # Rename revenue back to annual_revenue
    op.alter_column('customers', 'revenue',
                    new_column_name='annual_revenue')
    
    # Rename employees back to employee_count
    op.alter_column('customers', 'employees',
                    new_column_name='employee_count')
    
    # Remove external system URL columns
    op.drop_column('customers', 'salesforce_url')
    op.drop_column('customers', 'govwin_url')
    op.drop_column('customers', 'usaspending_url')
