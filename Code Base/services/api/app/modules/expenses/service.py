"""Group trip expenses ("hisaab"): who paid what, who owes whom, and how to settle up.

Access: the trip owner and members who joined with the invite code. Outsiders get 404 so trip
ids cannot be probed (10-Security-Privacy §1). Anyone on the trip may add expenses; only the
person who added a line, or the trip owner, may delete it.
"""

from __future__ import annotations

import uuid
from collections import defaultdict
from datetime import UTC, datetime
from zoneinfo import ZoneInfo

from app.core.config import settings
from app.core.constants import ITINERARY_TIMEZONE
from app.core.enums import ExpenseCategory
from app.core.errors import DomainValidationError, ForbiddenError, NotFoundError
from app.modules.expenses import ledger
from app.modules.expenses.models import TripExpense, TripExpenseShare
from app.modules.expenses.repository import ExpenseRepository
from app.modules.expenses.schemas import (
    BalanceOut,
    CategoryTotal,
    ExpenseCreate,
    ExpenseOut,
    ExpenseSummaryOut,
    PersonOut,
    SettlementCreate,
    ShareOut,
    TransferOut,
)
from app.modules.trips.models import Trip

FORMER_MEMBER = "Former member"


class ExpenseService:
    def __init__(self, repo: ExpenseRepository) -> None:
        self.repo = repo

    # ----------------------------------------------------------------- access
    async def _trip_people(self, trip_id: uuid.UUID, user_id: uuid.UUID) -> tuple[Trip, list[uuid.UUID]]:
        """The trip and everyone on it (owner first). 404 unless the caller is one of them."""
        trip = await self.repo.get_trip(trip_id)
        if trip is None:
            raise NotFoundError("Trip not found", code="trip_not_found")
        people = list(dict.fromkeys([trip.user_id, *await self.repo.member_user_ids(trip_id)]))
        if user_id not in people:
            raise NotFoundError("Trip not found", code="trip_not_found")
        return trip, people

    @staticmethod
    def _require_on_trip(ids: list[uuid.UUID], people: list[uuid.UUID]) -> None:
        if any(i not in people for i in ids):
            raise DomainValidationError("Everyone in an expense must be on this trip", code="not_on_trip")

    # ------------------------------------------------------------- formatting
    @staticmethod
    def _person(uid: uuid.UUID | None, names: dict[uuid.UUID, str]) -> PersonOut:
        return PersonOut(user_id=uid, full_name=names.get(uid, FORMER_MEMBER) if uid else FORMER_MEMBER)

    def _out(
        self, e: TripExpense, names: dict[uuid.UUID, str], caller: uuid.UUID, owner: uuid.UUID
    ) -> ExpenseOut:
        return ExpenseOut(
            id=e.id,
            trip_id=e.trip_id,
            title=e.title,
            category=e.category,
            amount_pkr=e.amount_pkr,
            spent_on=e.spent_on,
            note=e.note,
            paid_by=self._person(e.paid_by, names),
            shares=[
                ShareOut(**self._person(s.user_id, names).model_dump(), amount_pkr=s.amount_pkr)
                for s in e.shares
            ],
            is_settlement=e.category == ExpenseCategory.SETTLEMENT,
            can_delete=caller in (e.created_by, owner),
            created_at=e.created_at,
        )

    async def _names_for(self, people: list[uuid.UUID], expenses: list[TripExpense]) -> dict[uuid.UUID, str]:
        ids = set(people)
        for e in expenses:
            if e.paid_by:
                ids.add(e.paid_by)
            ids.update(s.user_id for s in e.shares if s.user_id)
        return await self.repo.names(list(ids))

    # ---------------------------------------------------------------- queries
    async def list(self, trip_id: uuid.UUID, user_id: uuid.UUID) -> list[ExpenseOut]:
        trip, people = await self._trip_people(trip_id, user_id)
        rows = await self.repo.list_expenses(trip_id)
        names = await self._names_for(people, rows)
        return [self._out(e, names, user_id, trip.user_id) for e in rows]

    async def summary(self, trip_id: uuid.UUID, user_id: uuid.UUID) -> ExpenseSummaryOut:
        trip, people = await self._trip_people(trip_id, user_id)
        rows = await self.repo.list_expenses(trip_id)
        names = await self._names_for(people, rows)

        # Deleted accounts (NULL ids) drop out of balances; their history stays in the list.
        entries = [
            ledger.LedgerEntry(
                paid_by=e.paid_by,
                amount_pkr=e.amount_pkr,
                shares=[ledger.Share(s.user_id, s.amount_pkr) for s in e.shares if s.user_id],
            )
            for e in rows
            if e.paid_by
        ]
        bal = ledger.balances(entries, people)
        transfers = ledger.settle_up(bal)

        by_cat: dict[ExpenseCategory, int] = defaultdict(int)
        for e in rows:
            if e.category != ExpenseCategory.SETTLEMENT:
                by_cat[e.category] += e.amount_pkr
        total = sum(by_cat.values())
        planned = await self.repo.planned_budget(trip)
        mine = next((b.net_pkr for b in bal if b.user_id == user_id), 0)
        return ExpenseSummaryOut(
            trip_id=trip_id,
            total_spent_pkr=total,
            planned_budget_pkr=planned,
            budget_used_pct=round(total * 100 / planned) if planned else None,
            per_person_pkr=round(total / len(people)) if people else total,
            people=[self._person(p, names) for p in people],
            by_category=[
                CategoryTotal(category=c, amount_pkr=a)
                for c, a in sorted(by_cat.items(), key=lambda kv: (-kv[1], kv[0].value))
            ],
            balances=[
                BalanceOut(
                    **self._person(b.user_id, names).model_dump(),
                    paid_pkr=b.paid_pkr,
                    owed_pkr=b.owed_pkr,
                    net_pkr=b.net_pkr,
                )
                for b in bal
            ],
            settle_up=[
                TransferOut(
                    from_person=self._person(t.from_user_id, names),
                    to_person=self._person(t.to_user_id, names),
                    amount_pkr=t.amount_pkr,
                )
                for t in transfers
            ],
            my_net_pkr=mine,
        )

    # -------------------------------------------------------------- commands
    async def _guard_capacity(self, trip_id: uuid.UUID) -> None:
        if await self.repo.count_expenses(trip_id) >= settings.max_expenses_per_trip:
            raise DomainValidationError("This trip has reached its expense limit", code="expense_limit")

    @staticmethod
    def _today():
        return datetime.now(ZoneInfo(ITINERARY_TIMEZONE)).date()

    async def create(self, trip_id: uuid.UUID, user_id: uuid.UUID, data: ExpenseCreate) -> ExpenseOut:
        trip, people = await self._trip_people(trip_id, user_id)
        await self._guard_capacity(trip_id)
        payer = data.paid_by_user_id or user_id
        if data.split == "exact":
            shares = [ledger.Share(s.user_id, s.amount_pkr) for s in data.exact_shares if s.amount_pkr > 0]
        else:
            shares = ledger.split_equally(data.amount_pkr, data.split_user_ids or people)
        self._require_on_trip([payer, *(s.user_id for s in shares)], people)

        expense = TripExpense(
            trip_id=trip_id,
            paid_by=payer,
            created_by=user_id,
            title=data.title.strip(),
            category=data.category,
            amount_pkr=data.amount_pkr,
            spent_on=data.spent_on or self._today(),
            note=data.note,
            created_at=datetime.now(UTC),
            shares=[TripExpenseShare(user_id=s.user_id, amount_pkr=s.amount_pkr) for s in shares],
        )
        await self.repo.add(expense)
        names = await self._names_for(people, [expense])
        return self._out(expense, names, user_id, trip.user_id)

    async def settle(self, trip_id: uuid.UUID, user_id: uuid.UUID, data: SettlementCreate) -> ExpenseOut:
        trip, people = await self._trip_people(trip_id, user_id)
        await self._guard_capacity(trip_id)
        payer = data.from_user_id or user_id
        if payer == data.to_user_id:
            raise DomainValidationError("A settlement needs two different people", code="self_settlement")
        self._require_on_trip([payer, data.to_user_id], people)
        names = await self.repo.names([payer, data.to_user_id])
        expense = TripExpense(
            trip_id=trip_id,
            paid_by=payer,
            created_by=user_id,
            title=f"{names.get(payer, FORMER_MEMBER)} → {names.get(data.to_user_id, FORMER_MEMBER)}",
            category=ExpenseCategory.SETTLEMENT,
            amount_pkr=data.amount_pkr,
            spent_on=self._today(),
            note=data.note or data.method,
            created_at=datetime.now(UTC),
            # The receiver "consumes" the payment, which cancels the debt in the ledger.
            shares=[TripExpenseShare(user_id=data.to_user_id, amount_pkr=data.amount_pkr)],
        )
        await self.repo.add(expense)
        return self._out(expense, names, user_id, trip.user_id)

    async def delete(self, trip_id: uuid.UUID, expense_id: uuid.UUID, user_id: uuid.UUID) -> None:
        trip, _ = await self._trip_people(trip_id, user_id)
        expense = await self.repo.get_expense(expense_id)
        if expense is None or expense.trip_id != trip_id:
            raise NotFoundError("Expense not found", code="expense_not_found")
        if user_id not in (expense.created_by, trip.user_id):
            raise ForbiddenError(
                "Only the person who added this expense or the trip owner can delete it",
                code="not_expense_owner",
            )
        await self.repo.delete(expense)
