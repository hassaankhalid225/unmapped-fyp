from __future__ import annotations

import uuid
from datetime import date, datetime

from sqlalchemy import CheckConstraint, Date, DateTime, ForeignKey, Integer, String, UniqueConstraint, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.enums import ExpenseCategory
from app.db.base import Base, UUIDPk, pg_enum


class TripExpense(UUIDPk, Base):
    """One shared cost on a trip (or a settlement payment between two members). Integer PKR."""

    __tablename__ = "trip_expenses"
    __table_args__ = (CheckConstraint("amount_pkr > 0", name="amount_positive"),)

    trip_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("trips.id", ondelete="CASCADE"), index=True
    )
    # SET NULL keeps the group's ledger readable when a member deletes their account.
    paid_by: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), index=True
    )
    created_by: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL")
    )
    title: Mapped[str] = mapped_column(String(120))
    category: Mapped[ExpenseCategory] = mapped_column(
        pg_enum(ExpenseCategory, "expense_category"), default=ExpenseCategory.OTHER
    )
    amount_pkr: Mapped[int] = mapped_column(Integer)
    spent_on: Mapped[date] = mapped_column(Date)
    note: Mapped[str | None] = mapped_column(String(300))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    shares: Mapped[list[TripExpenseShare]] = relationship(
        cascade="all, delete-orphan", lazy="selectin", order_by="TripExpenseShare.id"
    )


class TripExpenseShare(UUIDPk, Base):
    """How much of an expense one person owes. Shares of an expense always sum to its amount."""

    __tablename__ = "trip_expense_shares"
    __table_args__ = (
        UniqueConstraint("expense_id", "user_id"),
        CheckConstraint("amount_pkr >= 0", name="share_non_negative"),
    )

    expense_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("trip_expenses.id", ondelete="CASCADE"), index=True
    )
    user_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), index=True
    )
    amount_pkr: Mapped[int] = mapped_column(Integer)
