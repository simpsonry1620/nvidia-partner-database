"""fix_partner_enum_values

Revision ID: 9c74d69d8b44
Revises: add_customer_aliases_system
Create Date: 2025-10-21 21:32:45.052706

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '9c74d69d8b44'
down_revision = 'add_customer_aliases_system'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Fix the partnertype enum to use correct values (enum VALUES not KEYS)
    # The Python enum has values like "SP", "OEM", "Specialty OEM" etc.
    # But the PostgreSQL enum was created with keys like "SOLUTION_PROVIDER", "OEM", etc.
    
    # Step 1: Drop the old partnertype enum (if exists)
    op.execute("DROP TYPE IF EXISTS partnertype CASCADE")
    
    # Step 2: Create new partnertype enum with correct values
    op.execute("""
        CREATE TYPE partnertype AS ENUM (
            'SP',
            'OEM', 
            'Specialty OEM',
            'Storage',
            'ISV',
            'Inception',
            'FSI',
            'CSP',
            'Defense Disruptors',
            'GSI',
            'SDP',
            'Distribution'
        )
    """)
    
    # Step 3: Convert partner_type column from VARCHAR to partnertype enum
    op.execute("""
        ALTER TABLE partners 
        ALTER COLUMN partner_type TYPE partnertype 
        USING partner_type::partnertype
    """)
    
    # Also do the same for partner_tier enum if needed
    op.execute("DROP TYPE IF EXISTS partnertier CASCADE")
    op.execute("""
        CREATE TYPE partnertier AS ENUM (
            'Elite',
            'Preferred',
            'Partner'
        )
    """)
    
    op.execute("""
        ALTER TABLE partners 
        ALTER COLUMN partner_tier TYPE partnertier 
        USING partner_tier::partnertier
    """)


def downgrade() -> None:
    # Revert columns back to VARCHAR
    op.execute("ALTER TABLE partners ALTER COLUMN partner_type TYPE VARCHAR(100)")
    op.execute("ALTER TABLE partners ALTER COLUMN partner_tier TYPE VARCHAR(50)")
    
    # Drop the new enum types
    op.execute("DROP TYPE IF EXISTS partnertype CASCADE")
    op.execute("DROP TYPE IF EXISTS partnertier CASCADE")
    
    # Optionally recreate the old (incorrect) enum types if needed
    # Not implementing full downgrade as it would recreate broken state
