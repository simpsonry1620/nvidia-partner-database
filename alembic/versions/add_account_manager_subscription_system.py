"""add account manager subscription system

Revision ID: add_account_manager_subscription_system
Revises: da4bb944c703
Create Date: 2024-12-19 10:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = 'add_account_manager_system'
down_revision = 'da4bb944c703'
branch_labels = None
depends_on = None


def upgrade():
    # Create account_managers table
    op.create_table('account_managers',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('name', sa.String(length=255), nullable=False),
        sa.Column('email', sa.String(length=255), nullable=False),
        sa.Column('phone', sa.String(length=50), nullable=True),
        sa.Column('role', sa.Enum('SENIOR_ACCOUNT_MANAGER', 'ACCOUNT_MANAGER', 'ASSOCIATE_ACCOUNT_MANAGER', 'PARTNER_ACCOUNT_MANAGER', 'CUSTOMER_SUCCESS_MANAGER', name='accountmanagerrole'), nullable=False),
        sa.Column('territory', sa.String(length=255), nullable=True),
        sa.Column('manager_since', sa.DateTime(), nullable=True),
        sa.Column('office_location', sa.String(length=255), nullable=True),
        sa.Column('timezone', sa.String(length=50), nullable=True),
        sa.Column('total_partners_managed', sa.Integer(), nullable=True),
        sa.Column('total_customers_managed', sa.Integer(), nullable=True),
        sa.Column('preferred_report_frequency', sa.String(length=50), nullable=True),
        sa.Column('notification_preferences', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('is_active', sa.Boolean(), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_account_managers_id'), 'account_managers', ['id'], unique=False)
    op.create_index(op.f('ix_account_managers_name'), 'account_managers', ['name'], unique=False)
    op.create_index(op.f('ix_account_managers_email'), 'account_managers', ['email'], unique=True)

    # Create reports table
    op.create_table('reports',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('name', sa.String(length=255), nullable=False),
        sa.Column('report_type', sa.Enum('PARTNER_PERFORMANCE', 'CUSTOMER_ANALYTICS', 'COMPETENCY_ANALYSIS', 'SOFTWARE_ADOPTION', 'REVENUE_ANALYSIS', 'INDUSTRY_FOCUS', 'GROWTH_METRICS', 'MARKET_PENETRATION', 'TECHNOLOGY_ADOPTION', 'CUSTOMER_HIERARCHY', name='reporttype'), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('parameters', postgresql.JSON(astext_type=sa.Text()), nullable=True),
        sa.Column('default_frequency', sa.String(length=50), nullable=True),
        sa.Column('category', sa.String(length=100), nullable=True),
        sa.Column('complexity_level', sa.String(length=50), nullable=True),
        sa.Column('requires_special_permission', sa.Boolean(), nullable=True),
        sa.Column('max_subscribers', sa.Integer(), nullable=True),
        sa.Column('estimated_generation_time', sa.Integer(), nullable=True),
        sa.Column('output_formats', postgresql.JSON(astext_type=sa.Text()), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('is_active', sa.Boolean(), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_reports_id'), 'reports', ['id'], unique=False)
    op.create_index(op.f('ix_reports_name'), 'reports', ['name'], unique=True)

    # Create subscriptions table
    op.create_table('subscriptions',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('account_manager_id', sa.Integer(), nullable=False),
        sa.Column('report_id', sa.Integer(), nullable=False),
        sa.Column('frequency', sa.Enum('DAILY', 'WEEKLY', 'MONTHLY', 'QUARTERLY', 'YEARLY', 'ON_DEMAND', name='subscriptionfrequency'), nullable=False),
        sa.Column('status', sa.Enum('ACTIVE', 'PAUSED', 'CANCELLED', 'EXPIRED', name='subscriptionstatus'), nullable=False),
        sa.Column('partner_filters', postgresql.JSON(astext_type=sa.Text()), nullable=True),
        sa.Column('customer_filters', postgresql.JSON(astext_type=sa.Text()), nullable=True),
        sa.Column('competency_filters', postgresql.JSON(astext_type=sa.Text()), nullable=True),
        sa.Column('software_filters', postgresql.JSON(astext_type=sa.Text()), nullable=True),
        sa.Column('geographic_filters', postgresql.JSON(astext_type=sa.Text()), nullable=True),
        sa.Column('custom_filters', postgresql.JSON(astext_type=sa.Text()), nullable=True),
        sa.Column('delivery_email', sa.String(length=255), nullable=True),
        sa.Column('delivery_format', sa.String(length=50), nullable=True),
        sa.Column('include_attachments', sa.Boolean(), nullable=True),
        sa.Column('next_generation_date', sa.DateTime(), nullable=True),
        sa.Column('last_generated_date', sa.DateTime(), nullable=True),
        sa.Column('last_generated_file_path', sa.String(length=500), nullable=True),
        sa.Column('notify_on_generation', sa.Boolean(), nullable=True),
        sa.Column('notify_on_failure', sa.Boolean(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('is_active', sa.Boolean(), nullable=True),
        sa.ForeignKeyConstraint(['account_manager_id'], ['account_managers.id'], ),
        sa.ForeignKeyConstraint(['report_id'], ['reports.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_subscriptions_id'), 'subscriptions', ['id'], unique=False)

    # Create account_manager_partners table
    op.create_table('account_manager_partners',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('account_manager_id', sa.Integer(), nullable=False),
        sa.Column('partner_id', sa.Integer(), nullable=False),
        sa.Column('is_primary', sa.Boolean(), nullable=True),
        sa.Column('assignment_date', sa.DateTime(), server_default=sa.text('now()'), nullable=True),
        sa.Column('responsibilities', sa.Text(), nullable=True),
        sa.Column('notes', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('is_active', sa.Boolean(), nullable=True),
        sa.ForeignKeyConstraint(['account_manager_id'], ['account_managers.id'], ),
        sa.ForeignKeyConstraint(['partner_id'], ['partners.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_account_manager_partners_id'), 'account_manager_partners', ['id'], unique=False)

    # Create account_manager_customers table
    op.create_table('account_manager_customers',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('account_manager_id', sa.Integer(), nullable=False),
        sa.Column('customer_id', sa.Integer(), nullable=False),
        sa.Column('is_primary', sa.Boolean(), nullable=True),
        sa.Column('assignment_date', sa.DateTime(), server_default=sa.text('now()'), nullable=True),
        sa.Column('responsibilities', sa.Text(), nullable=True),
        sa.Column('notes', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('is_active', sa.Boolean(), nullable=True),
        sa.ForeignKeyConstraint(['account_manager_id'], ['account_managers.id'], ),
        sa.ForeignKeyConstraint(['customer_id'], ['customers.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_account_manager_customers_id'), 'account_manager_customers', ['id'], unique=False)


def downgrade():
    # Drop tables in reverse order
    op.drop_index(op.f('ix_account_manager_customers_id'), table_name='account_manager_customers')
    op.drop_table('account_manager_customers')
    
    op.drop_index(op.f('ix_account_manager_partners_id'), table_name='account_manager_partners')
    op.drop_table('account_manager_partners')
    
    op.drop_index(op.f('ix_subscriptions_id'), table_name='subscriptions')
    op.drop_table('subscriptions')
    
    op.drop_index(op.f('ix_reports_name'), table_name='reports')
    op.drop_index(op.f('ix_reports_id'), table_name='reports')
    op.drop_table('reports')
    
    op.drop_index(op.f('ix_account_managers_email'), table_name='account_managers')
    op.drop_index(op.f('ix_account_managers_name'), table_name='account_managers')
    op.drop_index(op.f('ix_account_managers_id'), table_name='account_managers')
    op.drop_table('account_managers')
    
    # Drop enums
    op.execute("DROP TYPE IF EXISTS accountmanagerrole")
    op.execute("DROP TYPE IF EXISTS reporttype")
    op.execute("DROP TYPE IF EXISTS subscriptionfrequency")
    op.execute("DROP TYPE IF EXISTS subscriptionstatus")
