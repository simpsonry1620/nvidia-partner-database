"""Add partner external URLs ownership and employee metrics fields

Revision ID: 843165255135
Revises: 7f65ccfdd37c
Create Date: 2025-10-01 15:06:19.086646

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = '843165255135'
down_revision = '7f65ccfdd37c'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Add new partner fields only - customer changes and enum conversions removed for this migration
    op.add_column('partners', sa.Column('total_revenue', sa.Float(), nullable=True))
    op.add_column('partners', sa.Column('nvidia_revenue', sa.Float(), nullable=True))
    op.add_column('partners', sa.Column('developer_count', sa.Integer(), nullable=True))
    op.add_column('partners', sa.Column('nvidia_developers', sa.Integer(), nullable=True))
    op.add_column('partners', sa.Column('cagr', sa.Float(), nullable=True))
    op.add_column('partners', sa.Column('nvidia_cagr', sa.Float(), nullable=True))
    op.add_column('partners', sa.Column('top_government_customers', postgresql.ARRAY(sa.String()), nullable=True))
    
    # External system URLs
    op.add_column('partners', sa.Column('salesforce_url', sa.String(length=500), nullable=True))
    op.add_column('partners', sa.Column('govwin_url', sa.String(length=500), nullable=True))
    op.add_column('partners', sa.Column('usaspending_url', sa.String(length=500), nullable=True))
    op.add_column('partners', sa.Column('linkedin_url', sa.String(length=500), nullable=True))
    
    # Ownership information
    op.add_column('partners', sa.Column('account_owner', sa.String(length=255), nullable=True))
    op.add_column('partners', sa.Column('sa_owner', sa.String(length=255), nullable=True))
    
    # Employee counts by department
    op.add_column('partners', sa.Column('sales_employee_count', sa.Integer(), nullable=True))
    op.add_column('partners', sa.Column('developer_employee_count', sa.Integer(), nullable=True))
    op.add_column('partners', sa.Column('business_development_employee_count', sa.Integer(), nullable=True))
    op.add_column('partners', sa.Column('support_employee_count', sa.Integer(), nullable=True))
    op.add_column('partners', sa.Column('other_employee_count', sa.Integer(), nullable=True))
    
    # Employee growth metrics (1 year, as percentage)
    op.add_column('partners', sa.Column('sales_employee_1yr_growth', sa.Float(), nullable=True))
    op.add_column('partners', sa.Column('developer_employee_1yr_growth', sa.Float(), nullable=True))
    op.add_column('partners', sa.Column('business_development_employee_1yr_growth', sa.Float(), nullable=True))
    op.add_column('partners', sa.Column('support_employee_1yr_growth', sa.Float(), nullable=True))
    op.add_column('partners', sa.Column('other_employee_1yr_growth', sa.Float(), nullable=True))


def downgrade() -> None:
    # Remove partner fields added in upgrade
    op.drop_column('partners', 'other_employee_1yr_growth')
    op.drop_column('partners', 'support_employee_1yr_growth')
    op.drop_column('partners', 'business_development_employee_1yr_growth')
    op.drop_column('partners', 'developer_employee_1yr_growth')
    op.drop_column('partners', 'sales_employee_1yr_growth')
    op.drop_column('partners', 'other_employee_count')
    op.drop_column('partners', 'support_employee_count')
    op.drop_column('partners', 'business_development_employee_count')
    op.drop_column('partners', 'developer_employee_count')
    op.drop_column('partners', 'sales_employee_count')
    op.drop_column('partners', 'sa_owner')
    op.drop_column('partners', 'account_owner')
    op.drop_column('partners', 'linkedin_url')
    op.drop_column('partners', 'usaspending_url')
    op.drop_column('partners', 'govwin_url')
    op.drop_column('partners', 'salesforce_url')
    op.drop_column('partners', 'top_government_customers')
    op.drop_column('partners', 'nvidia_cagr')
    op.drop_column('partners', 'cagr')
    op.drop_column('partners', 'nvidia_developers')
    op.drop_column('partners', 'developer_count')
    op.drop_column('partners', 'nvidia_revenue')
    op.drop_column('partners', 'total_revenue')
