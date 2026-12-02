"""trip expenses: shared group costs and their per-person shares (integer PKR)

- trip_expenses: one cost (or a settlement payment) on a trip. paid_by/created_by are
  SET NULL so the group's ledger survives a member deleting their account.
- trip_expense_shares: how much of an expense each person owes; shares sum to the amount.

Revision ID: c4e8a1d2f3b7
Revises: a3c5e7f9b1d2
Create Date: 2026-12-02 01:00:00.000000
"""

from collections.abc import Sequence

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision: str = "c4e8a1d2f3b7"
down_revision: str | None = "a3c5e7f9b1d2"
branch_labels: Sequence[str] | None = None
depends_on: Sequence[str] | None = None

expense_category_enum = postgresql.ENUM(
    "fuel",
    "food",
    "stay",
    "transport",
    "tickets",
    "guide",
    "shopping",
    "other",
    "settlement",
    name="expense_category",
    create_type=False,
)


def _uuid_fk(name: str, target: str, ondelete: str, *, nullable: bool) -> sa.Column:
    return sa.Column(
        name, postgresql.UUID(as_uuid=True), sa.ForeignKey(target, ondelete=ondelete), nullable=nullable
    )


def upgrade() -> None:
    expense_category_enum.create(op.get_bind(), checkfirst=True)

    op.create_table(
        "trip_expenses",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        _uuid_fk("trip_id", "trips.id", "CASCADE", nullable=False),
        _uuid_fk("paid_by", "users.id", "SET NULL", nullable=True),
        _uuid_fk("created_by", "users.id", "SET NULL", nullable=True),
        sa.Column("title", sa.String(length=120), nullable=False),
        sa.Column("category", expense_category_enum, nullable=False, server_default="other"),
        sa.Column("amount_pkr", sa.Integer(), nullable=False),
        sa.Column("spent_on", sa.Date(), nullable=False),
        sa.Column("note", sa.String(length=300), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.CheckConstraint("amount_pkr > 0", name="amount_positive"),
    )
    op.create_index("ix_trip_expenses_trip_id", "trip_expenses", ["trip_id"])
    op.create_index("ix_trip_expenses_paid_by", "trip_expenses", ["paid_by"])

    op.create_table(
        "trip_expense_shares",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        _uuid_fk("expense_id", "trip_expenses.id", "CASCADE", nullable=False),
        _uuid_fk("user_id", "users.id", "SET NULL", nullable=True),
        sa.Column("amount_pkr", sa.Integer(), nullable=False),
        sa.UniqueConstraint("expense_id", "user_id", name="uq_trip_expense_shares_expense_id"),
        sa.CheckConstraint("amount_pkr >= 0", name="share_non_negative"),
    )
    op.create_index("ix_trip_expense_shares_expense_id", "trip_expense_shares", ["expense_id"])
    op.create_index("ix_trip_expense_shares_user_id", "trip_expense_shares", ["user_id"])


def downgrade() -> None:
    op.drop_table("trip_expense_shares")
    op.drop_table("trip_expenses")
    expense_category_enum.drop(op.get_bind(), checkfirst=True)
