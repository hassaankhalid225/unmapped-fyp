"""DB access for trip expenses. No business rules here."""

from __future__ import annotations

import uuid

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.expenses.models import TripExpense
from app.modules.social.models import TripMember
from app.modules.trips.models import ItineraryVersion, Trip
from app.modules.users.models import User


class ExpenseRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.s = session

    async def get_trip(self, trip_id: uuid.UUID) -> Trip | None:
        return await self.s.get(Trip, trip_id)

    async def member_user_ids(self, trip_id: uuid.UUID) -> list[uuid.UUID]:
        rows = await self.s.scalars(
            select(TripMember.user_id).where(TripMember.trip_id == trip_id).order_by(TripMember.joined_at)
        )
        return list(rows.all())

    async def names(self, user_ids: list[uuid.UUID]) -> dict[uuid.UUID, str]:
        if not user_ids:
            return {}
        rows = await self.s.execute(select(User.id, User.full_name).where(User.id.in_(user_ids)))
        return {uid: name for uid, name in rows.all()}

    async def list_expenses(self, trip_id: uuid.UUID) -> list[TripExpense]:
        rows = await self.s.scalars(
            select(TripExpense)
            .where(TripExpense.trip_id == trip_id)
            .order_by(TripExpense.spent_on.desc(), TripExpense.id.desc())
        )
        return list(rows.all())

    async def count_expenses(self, trip_id: uuid.UUID) -> int:
        return int(
            await self.s.scalar(select(func.count(TripExpense.id)).where(TripExpense.trip_id == trip_id)) or 0
        )

    async def get_expense(self, expense_id: uuid.UUID) -> TripExpense | None:
        return await self.s.get(TripExpense, expense_id)

    async def planned_budget(self, trip: Trip) -> int | None:
        summary = await self.s.scalar(
            select(ItineraryVersion.summary).where(
                ItineraryVersion.trip_id == trip.id, ItineraryVersion.version_no == trip.current_version_no
            )
        )
        budget = (summary or {}).get("budget_pkr") or {}
        total = budget.get("total")
        return int(total) if isinstance(total, int | float) else None

    async def add(self, expense: TripExpense) -> TripExpense:
        self.s.add(expense)
        await self.s.flush()
        return expense

    async def delete(self, expense: TripExpense) -> None:
        await self.s.delete(expense)
        await self.s.flush()
