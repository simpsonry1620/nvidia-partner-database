"""Team of Four core schema: employees and assignments

Revision ID: add_team_of_four_schema
Revises: 9c74d69d8b44
Create Date: 2025-10-22 00:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


# revision identifiers, used by Alembic.
revision = 'add_team_of_four_schema'
down_revision = '9c74d69d8b44'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # 1) Create teamrole enum type (uppercase literals)
    op.execute("""
        DO $$
        BEGIN
            IF NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'teamrole') THEN
                CREATE TYPE teamrole AS ENUM (
                    'ACCOUNT_PIC', 'SALES_OWNER', 'DEVREL_OWNER', 'INCEPTION_OWNER', 'SA_DEVTECH_OWNER'
                );
            END IF;
        END$$;
    """)

    # 2) Create nvidia_employees table
    op.create_table(
        'nvidia_employees',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('name', sa.String(length=255), nullable=False),
        sa.Column('title', sa.String(length=255), nullable=True),
        sa.Column('organization', sa.String(length=255), nullable=True),
        sa.Column('is_active', sa.Boolean(), nullable=False, server_default=sa.text('true')),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('CURRENT_TIMESTAMP'), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('CURRENT_TIMESTAMP'), nullable=False),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_nvidia_employees_id', 'nvidia_employees', ['id'], unique=False)
    op.create_index('ix_nvidia_employees_name', 'nvidia_employees', [sa.text('LOWER(name)')], unique=False, postgresql_using='btree')
    op.create_index('ix_nvidia_employees_active', 'nvidia_employees', ['is_active'], unique=False)

    # 3) Create nvidia_employee_assignments table
    op.create_table(
        'nvidia_employee_assignments',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('employee_id', sa.Integer(), nullable=False),
        sa.Column('partner_id', sa.Integer(), nullable=True),
        sa.Column('customer_id', sa.Integer(), nullable=True),
        sa.Column('team_role', postgresql.ENUM('ACCOUNT_PIC', 'SALES_OWNER', 'DEVREL_OWNER', 'INCEPTION_OWNER', 'SA_DEVTECH_OWNER', name='teamrole', create_type=False), nullable=False),
        sa.Column('is_active', sa.Boolean(), nullable=False, server_default=sa.text('true')),
        sa.Column('assigned_at', sa.DateTime(timezone=True), server_default=sa.text('CURRENT_TIMESTAMP'), nullable=False),
        sa.Column('assigned_by_employee_id', sa.Integer(), nullable=True),
        sa.Column('responsibilities', sa.Text(), nullable=True),
        sa.Column('notes', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('CURRENT_TIMESTAMP'), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('CURRENT_TIMESTAMP'), nullable=False),
        sa.CheckConstraint("((partner_id IS NOT NULL)::int + (customer_id IS NOT NULL)::int) = 1", name='chk_exactly_one_target'),
        sa.ForeignKeyConstraint(['employee_id'], ['nvidia_employees.id'], ),
        sa.ForeignKeyConstraint(['assigned_by_employee_id'], ['nvidia_employees.id'], ),
        sa.ForeignKeyConstraint(['partner_id'], ['partners.id'], ),
        sa.ForeignKeyConstraint(['customer_id'], ['customers.id'], ),
        sa.PrimaryKeyConstraint('id')
    )

    # Helpful indexes
    op.create_index('ix_nepa_employee_role_active', 'nvidia_employee_assignments', ['employee_id', 'team_role'], unique=False, postgresql_where=sa.text('is_active IS TRUE'))
    op.create_index('ix_nepa_partner_employee_active', 'nvidia_employee_assignments', ['partner_id', 'employee_id'], unique=False, postgresql_where=sa.text('partner_id IS NOT NULL AND is_active IS TRUE'))
    op.create_index('ix_nepa_customer_employee_active', 'nvidia_employee_assignments', ['customer_id', 'employee_id'], unique=False, postgresql_where=sa.text('customer_id IS NOT NULL AND is_active IS TRUE'))

    # One active assignee per role per partner/customer (partial unique indexes)
    op.create_index('ux_nepa_partner_role_active', 'nvidia_employee_assignments', ['partner_id', 'team_role'], unique=True, postgresql_where=sa.text('partner_id IS NOT NULL AND is_active IS TRUE'))
    op.create_index('ux_nepa_customer_role_active', 'nvidia_employee_assignments', ['customer_id', 'team_role'], unique=True, postgresql_where=sa.text('customer_id IS NOT NULL AND is_active IS TRUE'))

    # Optional compatibility views for legacy systems
    op.execute("""
        CREATE OR REPLACE VIEW v_account_manager_partners AS
        SELECT
            nea.partner_id,
            nea.employee_id,
            nea.team_role,
            nea.is_active,
            nea.assigned_at
        FROM nvidia_employee_assignments nea
        WHERE nea.partner_id IS NOT NULL;
    """)
    op.execute("""
        CREATE OR REPLACE VIEW v_account_manager_customers AS
        SELECT
            nea.customer_id,
            nea.employee_id,
            nea.team_role,
            nea.is_active,
            nea.assigned_at
        FROM nvidia_employee_assignments nea
        WHERE nea.customer_id IS NOT NULL;
    """)


def downgrade() -> None:
    # Drop views
    op.execute("DROP VIEW IF EXISTS v_account_manager_partners")
    op.execute("DROP VIEW IF EXISTS v_account_manager_customers")

    # Drop indexes
    op.drop_index('ux_nepa_customer_role_active', table_name='nvidia_employee_assignments')
    op.drop_index('ux_nepa_partner_role_active', table_name='nvidia_employee_assignments')
    op.drop_index('ix_nepa_customer_employee_active', table_name='nvidia_employee_assignments')
    op.drop_index('ix_nepa_partner_employee_active', table_name='nvidia_employee_assignments')
    op.drop_index('ix_nepa_employee_role_active', table_name='nvidia_employee_assignments')

    # Drop assignments table
    op.drop_table('nvidia_employee_assignments')

    # Drop employee indexes and table
    op.drop_index('ix_nvidia_employees_active', table_name='nvidia_employees')
    op.drop_index('ix_nvidia_employees_name', table_name='nvidia_employees')
    op.drop_index('ix_nvidia_employees_id', table_name='nvidia_employees')
    op.drop_table('nvidia_employees')

    # Drop enum type
    op.execute("DROP TYPE IF EXISTS teamrole")


