"""admin panel: admin_records table and reviews.is_hidden

admin_records keeps what the admin panel stores and the core tables have no column for
(checklists, notes, services, routes, settings). reviews.is_hidden lets a moderator hide
a review from the app without deleting it.

Revision ID: e6a1c3d5f7b9
Revises: d5f9b2e3a4c8
Create Date: 2026-12-28 17:00:00.000000
"""

from collections.abc import Sequence

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision: str = "e6a1c3d5f7b9"
down_revision: str | None = "d5f9b2e3a4c8"
branch_labels: Sequence[str] | None = None
depends_on: Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "admin_records",
        sa.Column("kind", sa.String(24), nullable=False),
        sa.Column("key", sa.String(64), nullable=False),
        sa.Column("data", postgresql.JSONB(), nullable=False),
        sa.Column("updated_by", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.PrimaryKeyConstraint("kind", "key", name="pk_admin_records"),
        sa.ForeignKeyConstraint(
            ["updated_by"], ["users.id"], name="fk_admin_records_updated_by_users", ondelete="SET NULL"
        ),
    )
    op.add_column("reviews", sa.Column("is_hidden", sa.Boolean(), server_default=sa.false(), nullable=False))


def downgrade() -> None:
    op.drop_column("reviews", "is_hidden")
    op.drop_table("admin_records")
