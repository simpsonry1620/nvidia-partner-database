"""Add fixed hierarchy denormalized columns to customers

Revision ID: add_customer_hierarchy_denorm
Revises: update_customer_schema
Create Date: 2025-08-08 00:00:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = 'add_customer_hierarchy_denorm'
down_revision = 'add_sub_industry_to_customers'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Add new columns
    with op.batch_alter_table('customers') as batch_op:
        batch_op.add_column(sa.Column('hierarchy_level', sa.Integer(), nullable=False, server_default='0'))
        batch_op.add_column(sa.Column('root_customer_id', sa.Integer(), nullable=True))
        batch_op.add_column(sa.Column('level1_customer_id', sa.Integer(), nullable=True))
        batch_op.add_column(sa.Column('level2_customer_id', sa.Integer(), nullable=True))
        batch_op.add_column(sa.Column('level3_customer_id', sa.Integer(), nullable=True))

    # Foreign keys
    op.create_foreign_key('fk_customers_root_customer_id_customers', 'customers', 'customers', ['root_customer_id'], ['id'])
    op.create_foreign_key('fk_customers_level1_customer_id_customers', 'customers', 'customers', ['level1_customer_id'], ['id'])
    op.create_foreign_key('fk_customers_level2_customer_id_customers', 'customers', 'customers', ['level2_customer_id'], ['id'])
    op.create_foreign_key('fk_customers_level3_customer_id_customers', 'customers', 'customers', ['level3_customer_id'], ['id'])

    # Indexes
    op.create_index('ix_customers_hierarchy_level', 'customers', ['hierarchy_level'])
    op.create_index('ix_customers_root_customer_id', 'customers', ['root_customer_id'])
    op.create_index('ix_customers_level1_customer_id', 'customers', ['level1_customer_id'])
    op.create_index('ix_customers_level2_customer_id', 'customers', ['level2_customer_id'])
    op.create_index('ix_customers_level3_customer_id', 'customers', ['level3_customer_id'])

    # Backfill roots
    op.execute(
        """
        UPDATE customers
        SET hierarchy_level = 0,
            root_customer_id = id,
            level1_customer_id = NULL,
            level2_customer_id = NULL,
            level3_customer_id = NULL
        WHERE parent_customer_id IS NULL;
        """
    )

    # Propagate ancestor chain up to 3 levels for existing rows.
    # Run multiple passes to ensure parents are initialized first.
    for _ in range(3):
        op.execute(
            """
            UPDATE customers AS c
            SET 
                hierarchy_level = CASE WHEN c.parent_customer_id IS NOT NULL THEN COALESCE(p.hierarchy_level, 0) + 1 ELSE c.hierarchy_level END,
                root_customer_id = CASE WHEN c.parent_customer_id IS NOT NULL THEN COALESCE(p.root_customer_id, p.id) ELSE c.root_customer_id END,
                level1_customer_id = CASE WHEN c.parent_customer_id IS NOT NULL THEN p.id ELSE c.level1_customer_id END,
                level2_customer_id = CASE WHEN c.parent_customer_id IS NOT NULL THEN p.level1_customer_id ELSE c.level2_customer_id END,
                level3_customer_id = CASE WHEN c.parent_customer_id IS NOT NULL THEN p.level2_customer_id ELSE c.level3_customer_id END
            FROM customers AS p
            WHERE c.parent_customer_id = p.id;
            """
        )


def downgrade() -> None:
    # Drop indexes
    op.drop_index('ix_customers_level3_customer_id', table_name='customers')
    op.drop_index('ix_customers_level2_customer_id', table_name='customers')
    op.drop_index('ix_customers_level1_customer_id', table_name='customers')
    op.drop_index('ix_customers_root_customer_id', table_name='customers')
    op.drop_index('ix_customers_hierarchy_level', table_name='customers')

    # Drop FKs
    op.drop_constraint('fk_customers_level3_customer_id_customers', 'customers', type_='foreignkey')
    op.drop_constraint('fk_customers_level2_customer_id_customers', 'customers', type_='foreignkey')
    op.drop_constraint('fk_customers_level1_customer_id_customers', 'customers', type_='foreignkey')
    op.drop_constraint('fk_customers_root_customer_id_customers', 'customers', type_='foreignkey')

    # Drop columns
    with op.batch_alter_table('customers') as batch_op:
        batch_op.drop_column('level3_customer_id')
        batch_op.drop_column('level2_customer_id')
        batch_op.drop_column('level1_customer_id')
        batch_op.drop_column('root_customer_id')
        batch_op.drop_column('hierarchy_level')


