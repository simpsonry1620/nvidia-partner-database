"""Backfill Team of Four data from legacy owner fields (non-blocking)

Revision ID: backfill_team_of_four_v1
Revises: add_team_of_four_schema
Create Date: 2025-10-22 00:05:00.000000

"""
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = 'backfill_team_of_four_v1'
down_revision = 'add_team_of_four_schema'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # 1) Seed nvidia_employees from distinct names in partners and account_managers
    # Normalize by LOWER(TRIM(name)) and insert one row per normalized name if not present
    op.execute(
        """
        WITH source_names AS (
            SELECT DISTINCT LOWER(TRIM(account_owner)) AS norm_name, account_owner AS raw
            FROM partners
            WHERE account_owner IS NOT NULL AND TRIM(account_owner) <> ''
            UNION
            SELECT DISTINCT LOWER(TRIM(sa_owner)) AS norm_name, sa_owner AS raw
            FROM partners
            WHERE sa_owner IS NOT NULL AND TRIM(sa_owner) <> ''
            UNION
            SELECT DISTINCT LOWER(TRIM(name)) AS norm_name, name AS raw
            FROM account_managers
            WHERE name IS NOT NULL AND TRIM(name) <> ''
        ),
        dedup AS (
            SELECT DISTINCT ON (norm_name) norm_name, raw
            FROM source_names
            WHERE norm_name IS NOT NULL AND norm_name <> ''
            ORDER BY norm_name, raw
        )
        INSERT INTO nvidia_employees (name, is_active)
        SELECT d.raw, TRUE
        FROM dedup d
        WHERE NOT EXISTS (
            SELECT 1 FROM nvidia_employees ne WHERE LOWER(ne.name) = d.norm_name
        );
        """
    )

    # 2) Backfill partner assignments for ACCOUNT_PIC and SA_DEVTECH_OWNER, avoiding duplicates
    # ACCOUNT_PIC from partners.account_owner
    op.execute(
        """
        INSERT INTO nvidia_employee_assignments (
            employee_id, partner_id, customer_id, team_role, is_active
        )
        SELECT ne.id AS employee_id, p.id AS partner_id, NULL AS customer_id, 'ACCOUNT_PIC'::teamrole AS team_role, TRUE AS is_active
        FROM partners p
        JOIN nvidia_employees ne ON LOWER(ne.name) = LOWER(TRIM(p.account_owner))
        WHERE p.account_owner IS NOT NULL AND TRIM(p.account_owner) <> ''
          AND NOT EXISTS (
              SELECT 1 FROM nvidia_employee_assignments x
              WHERE x.partner_id = p.id AND x.team_role = 'ACCOUNT_PIC'::teamrole AND x.is_active IS TRUE
          );
        """
    )

    # SA_DEVTECH_OWNER from partners.sa_owner
    op.execute(
        """
        INSERT INTO nvidia_employee_assignments (
            employee_id, partner_id, customer_id, team_role, is_active
        )
        SELECT ne.id AS employee_id, p.id AS partner_id, NULL AS customer_id, 'SA_DEVTECH_OWNER'::teamrole AS team_role, TRUE AS is_active
        FROM partners p
        JOIN nvidia_employees ne ON LOWER(ne.name) = LOWER(TRIM(p.sa_owner))
        WHERE p.sa_owner IS NOT NULL AND TRIM(p.sa_owner) <> ''
          AND NOT EXISTS (
              SELECT 1 FROM nvidia_employee_assignments x
              WHERE x.partner_id = p.id AND x.team_role = 'SA_DEVTECH_OWNER'::teamrole AND x.is_active IS TRUE
          );
        """
    )


def downgrade() -> None:
    # Non-destructive downgrade: only deactivate records created by this backfill is not reliably detectable.
    # For safety, we will not delete any employees; we will deactivate backfilled assignments where assigned_by_employee_id IS NULL.
    op.execute(
        """
        UPDATE nvidia_employee_assignments
        SET is_active = FALSE
        WHERE assigned_by_employee_id IS NULL
          AND assigned_at IS NOT NULL
          AND is_active IS TRUE;
        """
    )
