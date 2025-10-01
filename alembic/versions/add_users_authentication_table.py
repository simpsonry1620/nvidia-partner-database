"""add users authentication table

Revision ID: add_users_auth_table
Revises: remove_email_from_acctmgr
Create Date: 2025-10-01 16:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = 'add_users_auth_table'
down_revision = 'remove_email_from_acctmgr'
branch_labels = None
depends_on = None


def upgrade():
    """
    Create users table for web portal authentication.
    
    This table stores authentication credentials and links to account_managers when appropriate.
    Email is stored ONLY here (removed from account_managers for clean separation).
    """
    # Create UserRole enum (skip if already exists)
    user_role_enum = postgresql.ENUM(
        'SYSTEM_ADMIN',
        'EDITOR',
        'VIEWER',
        name='userrole',
        create_type=False  # Don't create, assume it exists
    )
    
    # Create users table
    op.create_table('users',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('email', sa.String(length=255), nullable=False),
        sa.Column('password_hash', sa.String(length=255), nullable=False),
        sa.Column('name', sa.String(length=255), nullable=False),
        sa.Column('role', user_role_enum, nullable=False, server_default='VIEWER'),
        sa.Column('account_manager_id', sa.Integer(), nullable=True),
        sa.Column('is_active', sa.Boolean(), nullable=False, server_default='true'),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('last_login', sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(['account_manager_id'], ['account_managers.id'], ondelete='SET NULL'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('account_manager_id', name='unique_account_manager'),
        sa.UniqueConstraint('email')
    )
    
    # Create indexes
    op.create_index(op.f('ix_users_id'), 'users', ['id'], unique=False)
    op.create_index(op.f('ix_users_email'), 'users', ['email'], unique=True)
    op.create_index(op.f('ix_users_account_manager_id'), 'users', ['account_manager_id'], unique=False)
    op.create_index(op.f('ix_users_role'), 'users', ['role'], unique=False)
    
    # Add table and column comments
    op.execute("COMMENT ON TABLE users IS 'Web portal user accounts for authentication and authorization'")
    op.execute("COMMENT ON COLUMN users.email IS 'User email address - single source of truth for authentication'")
    op.execute("COMMENT ON COLUMN users.password_hash IS 'Bcrypt hashed password (never store plaintext)'")
    op.execute("COMMENT ON COLUMN users.account_manager_id IS 'Optional link to account_managers table for NVIDIA staff'")
    op.execute("COMMENT ON COLUMN users.role IS 'Web portal permission level (SYSTEM_ADMIN, EDITOR, VIEWER)'")
    
    # Insert initial system administrator
    # Password: ChangeMe123! (MUST be changed after first login)
    # Generated with: bcrypt.hashpw(b"ChangeMe123!", bcrypt.gensalt(12))
    op.execute("""
        INSERT INTO users (email, password_hash, name, role, is_active)
        VALUES (
            'admin@nvidia.com',
            '$2a$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5GyYIeWHvJa8i',
            'System Administrator',
            'SYSTEM_ADMIN',
            true
        );
    """)


def downgrade():
    """
    Remove users table and UserRole enum.
    
    WARNING: This will delete all user accounts. Backup first!
    """
    # Drop indexes
    op.drop_index(op.f('ix_users_role'), table_name='users')
    op.drop_index(op.f('ix_users_account_manager_id'), table_name='users')
    op.drop_index(op.f('ix_users_email'), table_name='users')
    op.drop_index(op.f('ix_users_id'), table_name='users')
    
    # Drop table
    op.drop_table('users')
    
    # Drop enum
    user_role_enum = postgresql.ENUM(
        'SYSTEM_ADMIN',
        'EDITOR',
        'VIEWER',
        name='userrole'
    )
    user_role_enum.drop(op.get_bind(), checkfirst=True)

