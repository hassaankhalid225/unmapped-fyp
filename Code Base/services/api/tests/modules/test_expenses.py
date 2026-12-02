"""Shared trip expenses: ledger maths, access rules, settle-up and the HTTP surface."""

from __future__ import annotations

import itertools
import random
import uuid
from datetime import date
from types import SimpleNamespace

import pytest
from pydantic import ValidationError

from app.core.enums import ExpenseCategory
from app.core.errors import DomainValidationError, ForbiddenError, NotFoundError
from app.modules.expenses import ledger
from app.modules.expenses.repository import ExpenseRepository
from app.modules.expenses.schemas import ExpenseCreate, SettlementCreate
from app.modules.expenses.service import FORMER_MEMBER, ExpenseService

A, B, C, D = (uuid.UUID(int=i) for i in range(1, 5))


# ---------------------------------------------------------------- ledger
def test_split_equally_sums_exactly_and_spreads_remainder():
    shares = ledger.split_equally(1000, [A, B, C])
    assert [s.amount_pkr for s in shares] == [334, 333, 333]
    assert sum(s.amount_pkr for s in shares) == 1000


def test_split_equally_drops_duplicates_and_rejects_bad_input():
    assert [s.user_id for s in ledger.split_equally(10, [A, A, B])] == [A, B]
    with pytest.raises(ValueError):
        ledger.split_equally(0, [A])
    with pytest.raises(ValueError):
        ledger.split_equally(100, [])


def test_balances_include_idle_members():
    entries = [ledger.LedgerEntry(A, 900, ledger.split_equally(900, [A, B, C]))]
    rows = {b.user_id: b for b in ledger.balances(entries, people=[A, B, C, D])}
    assert rows[A].net_pkr == 600
    assert rows[B].net_pkr == rows[C].net_pkr == -300
    assert rows[D].net_pkr == 0 and rows[D].paid_pkr == 0


def test_settle_up_classic_three_way():
    # A paid fuel 3000 for all; B paid food 1500 for all. Each owes 1500.
    entries = [
        ledger.LedgerEntry(A, 3000, ledger.split_equally(3000, [A, B, C])),
        ledger.LedgerEntry(B, 1500, ledger.split_equally(1500, [A, B, C])),
    ]
    transfers = ledger.settle_up(ledger.balances(entries))
    assert transfers == [ledger.Transfer(C, A, 1500)]


def test_settlement_entry_clears_the_debt():
    entries = [ledger.LedgerEntry(A, 1000, ledger.split_equally(1000, [A, B]))]
    assert ledger.settle_up(ledger.balances(entries)) == [ledger.Transfer(B, A, 500)]
    entries.append(ledger.LedgerEntry(B, 500, [ledger.Share(A, 500)]))  # B pays A back
    assert ledger.settle_up(ledger.balances(entries)) == []


@pytest.mark.parametrize("seed", range(25))
def test_settle_up_property_zeroes_everything(seed):
    rng = random.Random(seed)
    people = [uuid.UUID(int=i) for i in range(1, rng.randint(2, 7))]
    entries = []
    for _ in range(rng.randint(1, 15)):
        sharers = rng.sample(people, rng.randint(1, len(people)))
        amount = rng.randint(1, 50_000)
        entries.append(ledger.LedgerEntry(rng.choice(people), amount, ledger.split_equally(amount, sharers)))
    rows = ledger.balances(entries, people)
    assert sum(b.net_pkr for b in rows) == 0  # money is conserved
    transfers = ledger.settle_up(rows)
    assert len(transfers) <= max(0, len(people) - 1)
    net = {b.user_id: b.net_pkr for b in rows}
    for t in transfers:
        assert t.amount_pkr > 0 and t.from_user_id != t.to_user_id
        net[t.from_user_id] += t.amount_pkr
        net[t.to_user_id] -= t.amount_pkr
    assert all(v == 0 for v in net.values())
    assert transfers == ledger.settle_up(rows)  # deterministic


# --------------------------------------------------------------- schemas
def test_exact_split_must_add_up():
    with pytest.raises(ValidationError):
        ExpenseCreate(
            title="Hotel",
            amount_pkr=1000,
            split="exact",
            exact_shares=[{"user_id": A, "amount_pkr": 600}, {"user_id": B, "amount_pkr": 300}],
        )
    ok = ExpenseCreate(
        title="Hotel",
        amount_pkr=900,
        split="exact",
        exact_shares=[{"user_id": A, "amount_pkr": 600}, {"user_id": B, "amount_pkr": 300}],
    )
    assert ok.split == "exact"


def test_schema_guards():
    with pytest.raises(ValidationError):
        ExpenseCreate(title="x", amount_pkr=0)
    with pytest.raises(ValidationError):
        ExpenseCreate(title="x", amount_pkr=10, category=ExpenseCategory.SETTLEMENT)
    with pytest.raises(ValidationError):
        ExpenseCreate(title="x", amount_pkr=10, split="exact")
    with pytest.raises(ValidationError):
        SettlementCreate(to_user_id=A, from_user_id=A, amount_pkr=10)


# --------------------------------------------------------------- service
class FakeExpenseRepo:
    """In-memory stand-in for ExpenseRepository."""

    def __init__(self, owner=A, members=(B, C), budget=30_000) -> None:
        self.trip = SimpleNamespace(id=uuid.uuid4(), user_id=owner, current_version_no=1)
        self.members = list(members)
        self.budget = budget
        self.rows: list = []
        self.people_names = {A: "Ali Khan", B: "Bilal", C: "Chanda", D: "Danish"}

    async def get_trip(self, trip_id):
        return self.trip if trip_id == self.trip.id else None

    async def member_user_ids(self, trip_id):
        return self.members

    async def names(self, ids):
        return {i: self.people_names[i] for i in ids if i in self.people_names}

    async def list_expenses(self, trip_id):
        return list(reversed(self.rows))

    async def count_expenses(self, trip_id):
        return len(self.rows)

    async def get_expense(self, expense_id):
        return next((e for e in self.rows if e.id == expense_id), None)

    async def planned_budget(self, trip):
        return self.budget

    async def add(self, e):
        e.id = uuid.uuid4()
        self.rows.append(e)
        return e

    async def delete(self, e):
        self.rows.remove(e)


@pytest.fixture
def repo():
    return FakeExpenseRepo()


@pytest.fixture
def svc(repo):
    return ExpenseService(repo)


async def test_create_defaults_to_everyone_and_caller(svc, repo):
    out = await svc.create(repo.trip.id, B, ExpenseCreate(title="Petrol", amount_pkr=3000, category="fuel"))
    assert out.paid_by.user_id == B and out.paid_by.full_name == "Bilal"
    assert {s.user_id for s in out.shares} == {A, B, C}
    assert sum(s.amount_pkr for s in out.shares) == 3000
    assert out.can_delete is True and out.is_settlement is False


async def test_outsider_gets_404_and_cannot_be_split_with(svc, repo):
    with pytest.raises(NotFoundError):
        await svc.list(repo.trip.id, D)
    with pytest.raises(DomainValidationError):
        await svc.create(repo.trip.id, A, ExpenseCreate(title="x", amount_pkr=100, split_user_ids=[A, D]))
    with pytest.raises(NotFoundError):
        await svc.list(uuid.uuid4(), A)


async def test_summary_budget_balances_and_settle_up(svc, repo):
    tid = repo.trip.id
    await svc.create(tid, A, ExpenseCreate(title="Hotel", amount_pkr=9000, category="stay"))
    await svc.create(tid, B, ExpenseCreate(title="Lunch", amount_pkr=3000, category="food"))
    s = await svc.summary(tid, C)
    assert s.total_spent_pkr == 12_000
    assert s.planned_budget_pkr == 30_000 and s.budget_used_pct == 40
    assert s.per_person_pkr == 4000
    assert [c.category for c in s.by_category] == [ExpenseCategory.STAY, ExpenseCategory.FOOD]
    net = {b.user_id: b.net_pkr for b in s.balances}
    assert net == {A: 5000, B: -1000, C: -4000}
    assert s.my_net_pkr == -4000
    plan = [(t.from_person.user_id, t.to_person.user_id, t.amount_pkr) for t in s.settle_up]
    assert plan == [(C, A, 4000), (B, A, 1000)]

    # C pays A by JazzCash; settlement is not counted as spending.
    paid = await svc.settle(tid, C, SettlementCreate(to_user_id=A, amount_pkr=4000, method="jazzcash"))
    assert paid.is_settlement and paid.title == "Chanda → Ali Khan"
    s2 = await svc.summary(tid, A)
    assert s2.total_spent_pkr == 12_000
    assert [(t.from_person.user_id, t.amount_pkr) for t in s2.settle_up] == [(B, 1000)]


async def test_settlement_rules(svc, repo):
    with pytest.raises(DomainValidationError):
        await svc.settle(repo.trip.id, A, SettlementCreate(to_user_id=A, amount_pkr=10))
    with pytest.raises(DomainValidationError):
        await svc.settle(repo.trip.id, A, SettlementCreate(to_user_id=D, amount_pkr=10))


async def test_delete_permissions(svc, repo):
    tid = repo.trip.id
    by_b = await svc.create(tid, B, ExpenseCreate(title="Chai", amount_pkr=300))
    with pytest.raises(ForbiddenError):
        await svc.delete(tid, by_b.id, C)
    listed = {e.id: e for e in await svc.list(tid, C)}
    assert listed[by_b.id].can_delete is False
    await svc.delete(tid, by_b.id, A)  # trip owner may delete anything
    assert repo.rows == []
    with pytest.raises(NotFoundError):
        await svc.delete(tid, by_b.id, A)


async def test_expense_limit(svc, repo, monkeypatch):
    from app.core.config import settings

    monkeypatch.setattr(settings, "max_expenses_per_trip", 1)
    await svc.create(repo.trip.id, A, ExpenseCreate(title="a", amount_pkr=1))
    with pytest.raises(DomainValidationError):
        await svc.create(repo.trip.id, A, ExpenseCreate(title="b", amount_pkr=1))


async def test_deleted_member_keeps_history_but_leaves_balances(svc, repo):
    tid = repo.trip.id
    out = await svc.create(tid, A, ExpenseCreate(title="Jeep", amount_pkr=600))
    repo.rows[0].paid_by = None  # payer deleted their account (FK SET NULL)
    rows = await svc.list(tid, A)
    assert rows[0].id == out.id and rows[0].paid_by.full_name == FORMER_MEMBER
    s = await svc.summary(tid, A)
    assert all(b.net_pkr == 0 for b in s.balances) and s.settle_up == []
    assert s.total_spent_pkr == 600


# ------------------------------------------------------------------ http
async def test_http_round_trip(client, user, monkeypatch):
    fake = FakeExpenseRepo(owner=user.id, members=[B])
    fake.people_names[user.id] = user.full_name
    counter = itertools.count()

    def _factory(session):
        next(counter)
        return fake

    monkeypatch.setattr("app.modules.expenses.router.ExpenseRepository", _factory)
    tid = fake.trip.id
    r = await client.post(
        f"/api/v1/trips/{tid}/expenses",
        json={"title": "Fuel", "amount_pkr": 2001, "category": "fuel", "spent_on": str(date(2027, 1, 5))},
    )
    assert r.status_code == 201, r.text
    assert [s["amount_pkr"] for s in r.json()["shares"]] == [1001, 1000]

    r = await client.get(f"/api/v1/trips/{tid}/expenses/summary")
    assert r.status_code == 200
    body = r.json()
    assert body["currency"] == "PKR" and body["my_net_pkr"] == 1000
    assert body["settle_up"][0]["amount_pkr"] == 1000

    r = await client.post(
        f"/api/v1/trips/{tid}/settlements", json={"to_user_id": str(user.id), "amount_pkr": 0}
    )
    assert r.status_code == 422
    r = await client.get(f"/api/v1/trips/{uuid.uuid4()}/expenses")
    assert r.status_code == 404
    assert next(counter) > 0


def test_repository_is_the_default_dependency():
    from app.modules.expenses import router as expenses_router

    assert expenses_router.ExpenseRepository is ExpenseRepository
