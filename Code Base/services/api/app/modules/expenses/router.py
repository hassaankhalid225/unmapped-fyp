"""Shared trip expenses: HTTP only. Logic lives in service.py, maths in ledger.py."""

from __future__ import annotations

import uuid

from fastapi import APIRouter, status

from app.api.deps import CurrentUser, SessionDep
from app.modules.expenses.repository import ExpenseRepository
from app.modules.expenses.schemas import ExpenseCreate, ExpenseOut, ExpenseSummaryOut, SettlementCreate
from app.modules.expenses.service import ExpenseService

router = APIRouter(prefix="/trips/{trip_id}", tags=["expenses"])


def _svc(session) -> ExpenseService:
    return ExpenseService(ExpenseRepository(session))


@router.get("/expenses", response_model=list[ExpenseOut])
async def list_expenses(trip_id: uuid.UUID, user: CurrentUser, session: SessionDep) -> list[ExpenseOut]:
    return await _svc(session).list(trip_id, user.id)


@router.post("/expenses", response_model=ExpenseOut, status_code=status.HTTP_201_CREATED)
async def add_expense(
    trip_id: uuid.UUID, data: ExpenseCreate, user: CurrentUser, session: SessionDep
) -> ExpenseOut:
    return await _svc(session).create(trip_id, user.id, data)


@router.delete("/expenses/{expense_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_expense(
    trip_id: uuid.UUID, expense_id: uuid.UUID, user: CurrentUser, session: SessionDep
) -> None:
    await _svc(session).delete(trip_id, expense_id, user.id)


@router.get("/expenses/summary", response_model=ExpenseSummaryOut)
async def expense_summary(trip_id: uuid.UUID, user: CurrentUser, session: SessionDep) -> ExpenseSummaryOut:
    """Totals, budget use, per-person balances and the shortest settle-up plan."""
    return await _svc(session).summary(trip_id, user.id)


@router.post("/settlements", response_model=ExpenseOut, status_code=status.HTTP_201_CREATED)
async def record_settlement(
    trip_id: uuid.UUID, data: SettlementCreate, user: CurrentUser, session: SessionDep
) -> ExpenseOut:
    return await _svc(session).settle(trip_id, user.id, data)
