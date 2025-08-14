"""Add industry hierarchy table and customer industry classification

Revision ID: 001
Revises: 
Create Date: 2024-01-01 00:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = '001'
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    # Create industry_hierarchies table
    op.create_table('industry_hierarchies',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('name', sa.String(length=255), nullable=False),
        sa.Column('code', sa.String(length=100), nullable=True),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('level', sa.Integer(), nullable=False),
        sa.Column('level_name', sa.String(length=50), nullable=False),
        sa.Column('parent_id', sa.Integer(), nullable=True),
        sa.Column('root_id', sa.Integer(), nullable=True),
        sa.Column('level1_id', sa.Integer(), nullable=True),
        sa.Column('level2_id', sa.Integer(), nullable=True),
        sa.Column('level3_id', sa.Integer(), nullable=True),
        sa.Column('level4_id', sa.Integer(), nullable=True),
        sa.Column('sort_order', sa.Integer(), nullable=True),
        sa.Column('is_leaf', sa.Boolean(), nullable=False, default=False),
        sa.Column('is_active', sa.Boolean(), nullable=False, default=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(['id'], ['industry_hierarchies.id'], ),
        sa.ForeignKeyConstraint(['level1_id'], ['industry_hierarchies.id'], ),
        sa.ForeignKeyConstraint(['level2_id'], ['industry_hierarchies.id'], ),
        sa.ForeignKeyConstraint(['level3_id'], ['industry_hierarchies.id'], ),
        sa.ForeignKeyConstraint(['level4_id'], ['industry_hierarchies.id'], ),
        sa.ForeignKeyConstraint(['parent_id'], ['industry_hierarchies.id'], ),
        sa.ForeignKeyConstraint(['root_id'], ['industry_hierarchies.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    
    # Create indexes for performance
    op.create_index('ix_industry_hierarchies_id', 'industry_hierarchies', ['id'], unique=False)
    op.create_index('ix_industry_hierarchies_name', 'industry_hierarchies', ['name'], unique=False)
    op.create_index('ix_industry_hierarchies_code', 'industry_hierarchies', ['code'], unique=False)
    op.create_index('ix_industry_hierarchies_level', 'industry_hierarchies', ['level'], unique=False)
    op.create_index('ix_industry_hierarchies_parent_id', 'industry_hierarchies', ['parent_id'], unique=False)
    op.create_index('ix_industry_hierarchies_root_id', 'industry_hierarchies', ['root_id'], unique=False)
    op.create_index('idx_industry_hierarchy_level_parent', 'industry_hierarchies', ['level', 'parent_id'], unique=False)
    op.create_index('idx_industry_hierarchy_root_level', 'industry_hierarchies', ['root_id', 'level'], unique=False)
    op.create_index('idx_industry_hierarchy_active', 'industry_hierarchies', ['is_active'], unique=False)
    
    # Add industry_hierarchy_id to customers table
    op.add_column('customers', sa.Column('industry_hierarchy_id', sa.Integer(), nullable=True))
    op.create_index('ix_customers_industry_hierarchy_id', 'customers', ['industry_hierarchy_id'], unique=False)
    op.create_foreign_key('fk_customers_industry_hierarchy_id', 'customers', 'industry_hierarchies', ['industry_hierarchy_id'], ['id'])


def downgrade():
    # Remove industry_hierarchy_id from customers table
    op.drop_constraint('fk_customers_industry_hierarchy_id', 'customers', type_='foreignkey')
    op.drop_index('ix_customers_industry_hierarchy_id', table_name='customers')
    op.drop_column('customers', 'industry_hierarchy_id')
    
    # Drop industry_hierarchies table
    op.drop_index('idx_industry_hierarchy_active', table_name='industry_hierarchies')
    op.drop_index('idx_industry_hierarchy_root_level', table_name='industry_hierarchies')
    op.drop_index('idx_industry_hierarchy_level_parent', table_name='industry_hierarchies')
    op.drop_index('ix_industry_hierarchies_root_id', table_name='industry_hierarchies')
    op.drop_index('ix_industry_hierarchies_parent_id', table_name='industry_hierarchies')
    op.drop_index('ix_industry_hierarchies_level', table_name='industry_hierarchies')
    op.drop_index('ix_industry_hierarchies_code', table_name='industry_hierarchies')
    op.drop_index('ix_industry_hierarchies_name', table_name='industry_hierarchies')
    op.drop_index('ix_industry_hierarchies_id', table_name='industry_hierarchies')
    op.drop_table('industry_hierarchies')
