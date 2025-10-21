"""Add customer aliases system

Revision ID: add_customer_aliases_system
Revises: add_genai_scorecard
Create Date: 2025-10-16 00:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = 'add_customer_aliases_system'
down_revision = 'add_genai_scorecard'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Add canonical_name field to customers table
    op.add_column('customers', sa.Column('canonical_name', sa.String(length=255), nullable=True))
    
    # Create indexes for canonical_name for search performance
    op.create_index(op.f('ix_customers_canonical_name'), 'customers', ['canonical_name'], unique=False)
    op.create_index(
        'ix_customers_canonical_name_lower',
        'customers',
        [sa.text('LOWER(canonical_name)')],
        postgresql_using='btree'
    )
    
    # Create customer_aliases table
    op.create_table(
        'customer_aliases',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('customer_id', sa.Integer(), nullable=False),
        sa.Column('alias_name', sa.String(length=255), nullable=False),
        sa.Column('alias_type', sa.String(length=50), nullable=True),
        sa.Column('is_primary', sa.Boolean(), nullable=False, server_default='false'),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.text('CURRENT_TIMESTAMP')),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.text('CURRENT_TIMESTAMP')),
        sa.Column('created_by', sa.String(length=100), nullable=True),
        sa.Column('notes', sa.Text(), nullable=True),
        sa.Column('is_active', sa.Boolean(), nullable=False, server_default='true'),
        sa.ForeignKeyConstraint(['customer_id'], ['customers.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('customer_id', 'alias_name', name='unique_alias_per_customer')
    )
    
    # Create indexes for customer_aliases for search performance
    op.create_index(op.f('ix_customer_aliases_customer_id'), 'customer_aliases', ['customer_id'], unique=False)
    op.create_index(op.f('ix_customer_aliases_alias_name'), 'customer_aliases', ['alias_name'], unique=False)
    op.create_index(
        'ix_customer_aliases_alias_name_lower',
        'customer_aliases',
        [sa.text('LOWER(alias_name)')],
        postgresql_using='btree'
    )
    op.create_index(op.f('ix_customer_aliases_alias_type'), 'customer_aliases', ['alias_type'], unique=False)
    op.create_index(op.f('ix_customer_aliases_is_primary'), 'customer_aliases', ['is_primary'], unique=False)


def downgrade() -> None:
    # Drop customer_aliases table and indexes
    op.drop_index('ix_customer_aliases_is_primary', table_name='customer_aliases')
    op.drop_index('ix_customer_aliases_alias_type', table_name='customer_aliases')
    op.drop_index('ix_customer_aliases_alias_name_lower', table_name='customer_aliases')
    op.drop_index(op.f('ix_customer_aliases_alias_name'), table_name='customer_aliases')
    op.drop_index(op.f('ix_customer_aliases_customer_id'), table_name='customer_aliases')
    op.drop_table('customer_aliases')
    
    # Drop canonical_name field and indexes from customers table
    op.drop_index('ix_customers_canonical_name_lower', table_name='customers')
    op.drop_index(op.f('ix_customers_canonical_name'), table_name='customers')
    op.drop_column('customers', 'canonical_name')
