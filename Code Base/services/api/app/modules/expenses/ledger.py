"""Pure money maths for shared trip expenses (no DB, no I/O). Integer PKR everywhere (AGENTS.md §7).

- `split_equally` divides an amount between people so the shares always add up exactly.
- `balances` turns expenses into "paid vs owed" per person.
- `settle_up` finds a short list of transfers that clears every balance (greedy: largest
  debtor pays largest creditor). It needs at most n-1 transfers for n people.
"""

from __future__ import annotations

import uuid
from collections import defaultdict
from collections.abc import Iterable, Sequence
from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Share:
    user_id: uuid.UUID
    amount_pkr: int


@dataclass(frozen=True, slots=True)
class LedgerEntry:
    """One expense as the ledger sees it: who paid, and how much each person owes of it."""

    paid_by: uuid.UUID
    amount_pkr: int
    shares: Sequence[Share]


@dataclass(frozen=True, slots=True)
class Balance:
    user_id: uuid.UUID
    paid_pkr: int
    owed_pkr: int

    @property
    def net_pkr(self) -> int:
        """Positive: others owe this person. Negative: this person owes others."""
        return self.paid_pkr - self.owed_pkr


@dataclass(frozen=True, slots=True)
class Transfer:
    from_user_id: uuid.UUID
    to_user_id: uuid.UUID
    amount_pkr: int


def split_equally(amount_pkr: int, user_ids: Sequence[uuid.UUID]) -> list[Share]:
    """Equal split; the leftover rupees go one each to the first people so the sum is exact."""
    if amount_pkr <= 0:
        raise ValueError("amount_pkr must be positive")
    unique = list(dict.fromkeys(user_ids))  # keep order, drop duplicates
    if not unique:
        raise ValueError("at least one person must share the expense")
    base, extra = divmod(amount_pkr, len(unique))
    return [Share(uid, base + (1 if i < extra else 0)) for i, uid in enumerate(unique)]


def balances(entries: Iterable[LedgerEntry], people: Iterable[uuid.UUID] = ()) -> list[Balance]:
    """Paid and owed totals per person. `people` adds zero rows for members with no activity."""
    paid: dict[uuid.UUID, int] = defaultdict(int)
    owed: dict[uuid.UUID, int] = defaultdict(int)
    order: dict[uuid.UUID, None] = dict.fromkeys(people)
    for e in entries:
        paid[e.paid_by] += e.amount_pkr
        order.setdefault(e.paid_by)
        for s in e.shares:
            owed[s.user_id] += s.amount_pkr
            order.setdefault(s.user_id)
    return [Balance(uid, paid[uid], owed[uid]) for uid in order]


def settle_up(rows: Iterable[Balance]) -> list[Transfer]:
    """Minimal-ish transfers that bring every net balance to zero.

    Deterministic: ties are broken by user id so the same ledger always gives the same plan.
    """
    creditors = sorted(
        ((b.net_pkr, b.user_id) for b in rows if b.net_pkr > 0), key=lambda t: (-t[0], str(t[1]))
    )
    debtors = sorted(
        ((-b.net_pkr, b.user_id) for b in rows if b.net_pkr < 0), key=lambda t: (-t[0], str(t[1]))
    )
    cred = [[amt, uid] for amt, uid in creditors]
    debt = [[amt, uid] for amt, uid in debtors]
    out: list[Transfer] = []
    i = j = 0
    while i < len(debt) and j < len(cred):
        pay = min(debt[i][0], cred[j][0])
        if pay > 0:
            out.append(Transfer(debt[i][1], cred[j][1], pay))
        debt[i][0] -= pay
        cred[j][0] -= pay
        if debt[i][0] == 0:
            i += 1
        if cred[j][0] == 0:
            j += 1
    return out
