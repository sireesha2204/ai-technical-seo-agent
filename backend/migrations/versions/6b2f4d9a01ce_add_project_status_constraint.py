"""Add project status integrity constraint.

Revision ID: 6b2f4d9a01ce
Revises: 145c8d59e56b
"""

from alembic import op

revision = "6b2f4d9a01ce"
down_revision = "145c8d59e56b"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_check_constraint(
        op.f("ck_projects_valid_status"),
        "projects",
        "status IN ('active', 'inactive', 'archived')",
    )


def downgrade() -> None:
    op.drop_constraint(
        op.f("ck_projects_valid_status"),
        "projects",
        type_="check",
    )
