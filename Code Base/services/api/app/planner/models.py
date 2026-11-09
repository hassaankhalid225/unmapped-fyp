"""Pure data structures used by the planner (no DB, no HTTP)."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True, slots=True)
class GeoPoint:
    lat: float
    lng: float


@dataclass(frozen=True, slots=True)
class PlannerSpot:
    id: str
    location: GeoPoint
    category: str
    visit_min: int
    credibility: float = 0.8
    popularity: float = 0.5
    is_hidden: bool = False
    access_difficulty: int = 1
    open_min: int = 0  # minutes after midnight
    close_min: int = 24 * 60
    entry_fee_pkr: int = 0


@dataclass(frozen=True, slots=True)
class PlannerRequest:
    start: GeoPoint
    days: int
    month: int
    pace: str = "normal"
    interests: frozenset[str] = frozenset()
    vehicle_type: str = "car"
    budget_band: str = "mid"
    people: int = 1
    locked_ids: frozenset[str] = frozenset()
    excluded_ids: frozenset[str] = frozenset()
    seed: int = 0


@dataclass(frozen=True, slots=True)
class PreviousPlan:
    """A prior plan, used for re-routing with stability."""

    day_spot_ids: tuple[tuple[str, ...], ...]
    stability_ratio: float = 0.5
    only_day: int | None = None  # re-route a single day; other days stay fixed


@dataclass(slots=True)
class PlannedStop:
    spot_id: str
    arrive_min: int
    depart_min: int
    travel_seconds: int
    travel_meters: int
    locked: bool = False


@dataclass(slots=True)
class DayPlan:
    day_index: int
    stops: list[PlannedStop] = field(default_factory=list)

    @property
    def spot_ids(self) -> list[str]:
        return [s.spot_id for s in self.stops]


@dataclass(slots=True)
class BudgetEstimate:
    fuel: int
    entry: int
    food: int
    stay: int

    @property
    def total(self) -> int:
        return self.fuel + self.entry + self.food + self.stay


@dataclass(slots=True)
class Plan:
    days: list[DayPlan]
    total_score: float
    total_travel_seconds: int
    total_travel_meters: int
    hidden_count: int
    budget: BudgetEstimate | None = None
    warnings: list[str] = field(default_factory=list)

    @property
    def spot_ids(self) -> set[str]:
        return {sid for d in self.days for sid in d.spot_ids}
