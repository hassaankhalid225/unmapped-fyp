from __future__ import annotations

import uuid
from datetime import date, datetime
from typing import Literal

from pydantic import BaseModel, Field, model_validator

from app.core.config import settings
from app.core.enums import ExpenseCategory

Amount = Field(ge=1, le=settings.max_expense_pkr)


class ExactShareIn(BaseModel):
    user_id: uuid.UUID
    amount_pkr: int = Field(ge=0, le=settings.max_expense_pkr)


class ExpenseCreate(BaseModel):
    """A shared cost. `split="equal"` divides it among `split_user_ids` (default: everyone on
    the trip); `split="exact"` uses `exact_shares`, which must add up to `amount_pkr`."""

    title: str = Field(min_length=1, max_length=120)
    amount_pkr: int = Amount
    category: ExpenseCategory = ExpenseCategory.OTHER
    paid_by_user_id: uuid.UUID | None = None  # default: the caller
    split: Literal["equal", "exact"] = "equal"
    split_user_ids: list[uuid.UUID] = Field(default_factory=list, max_length=30)
    exact_shares: list[ExactShareIn] = Field(default_factory=list, max_length=30)
    spent_on: date | None = None  # default: today (Asia/Karachi)
    note: str | None = Field(default=None, max_length=300)

    @model_validator(mode="after")
    def _check_split(self) -> ExpenseCreate:
        if self.category == ExpenseCategory.SETTLEMENT:
            raise ValueError("use POST /trips/{id}/settlements to record a settlement")
        if self.split == "exact":
            if not self.exact_shares:
                raise ValueError("exact_shares is required when split='exact'")
            ids = [s.user_id for s in self.exact_shares]
            if len(set(ids)) != len(ids):
                raise ValueError("exact_shares lists a person twice")
            if sum(s.amount_pkr for s in self.exact_shares) != self.amount_pkr:
                raise ValueError("exact_shares must add up to amount_pkr")
        return self


class SettlementCreate(BaseModel):
    """'I paid X rupees to Y' (cash, JazzCash, Easypaisa, bank). Clears part of a debt."""

    to_user_id: uuid.UUID
    amount_pkr: int = Amount
    from_user_id: uuid.UUID | None = None  # default: the caller
    method: Literal["cash", "jazzcash", "easypaisa", "bank", "other"] = "cash"
    note: str | None = Field(default=None, max_length=300)

    @model_validator(mode="after")
    def _not_self(self) -> SettlementCreate:
        if self.from_user_id is not None and self.from_user_id == self.to_user_id:
            raise ValueError("a settlement needs two different people")
        return self


class PersonOut(BaseModel):
    user_id: uuid.UUID | None
    full_name: str


class ShareOut(PersonOut):
    amount_pkr: int


class ExpenseOut(BaseModel):
    id: uuid.UUID
    trip_id: uuid.UUID
    title: str
    category: ExpenseCategory
    amount_pkr: int
    spent_on: date
    note: str | None = None
    paid_by: PersonOut
    shares: list[ShareOut]
    is_settlement: bool = False
    can_delete: bool = False
    created_at: datetime | None = None


class BalanceOut(PersonOut):
    paid_pkr: int
    owed_pkr: int
    net_pkr: int  # > 0: gets money back · < 0: owes money


class TransferOut(BaseModel):
    from_person: PersonOut
    to_person: PersonOut
    amount_pkr: int


class CategoryTotal(BaseModel):
    category: ExpenseCategory
    amount_pkr: int


class ExpenseSummaryOut(BaseModel):
    trip_id: uuid.UUID
    currency: Literal["PKR"] = "PKR"
    total_spent_pkr: int  # settlements excluded
    planned_budget_pkr: int | None = None  # the optimizer's estimate for this trip
    budget_used_pct: int | None = None
    per_person_pkr: int
    people: list[PersonOut]
    by_category: list[CategoryTotal]
    balances: list[BalanceOut]
    settle_up: list[TransferOut]
    my_net_pkr: int
