"""remove email from account_managers

Revision ID: remove_email_from_acctmgr
Revises: 7f65ccfdd37c
Create Date: 2025-10-01 14:00:00.000000

"""
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = 'remove_email_from_acctmgr'
down_revision = '7f65ccfdd37c'
branch_labels = None
depends_on = None


def upgrade():
    """
    Remove email column from account_managers table.
    
    Rationale: Not all account managers will be users. Email is for authentication only
    and should be stored in the users table. This eliminates data duplication and creates
    cleaner separation between business entities (account_managers) and authentication (users).
    """
    # Drop the unique index on email first
    op.drop_index('ix_account_managers_email', table_name='account_managers')
    
    # Drop the email column
    op.drop_column('account_managers', 'email')


def downgrade():
    """
    Add email column back to account_managers table.
    
    Note: This is for rollback only. If you need to restore email data,
    you'll need to restore from backup or re-sync from users table.
    """
    # Add email column back (as nullable to handle existing data)
    op.add_column('account_managers',
        sa.Column('email', sa.String(length=255), nullable=True)
    )
    
    # Recreate the index (but not unique since we'd have NULLs)
    op.create_index('ix_account_managers_email', 'account_managers', ['email'], unique=False)
    
    # Note: Data will be NULL. To restore emails, you would need to:
    # UPDATE account_managers am
    # SET email = u.email
    # FROM users u
    # WHERE u.account_manager_id = am.id;

