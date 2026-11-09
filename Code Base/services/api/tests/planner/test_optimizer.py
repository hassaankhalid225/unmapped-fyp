"""Planner tests — feasibility, locks, determinism, re-route stability, performance."""

from __future__ import annotations

import random
import time

import pytest

from app.planner import (
    GeoPoint,
    ItineraryOptimizer,
    PlannerRequest,
    PlannerSpot,
    PreviousPlan,
)
from app.planner import constants as C

MINGORA = GeoPoint(34.7717, 72.3600)
CATEGORIES = ["viewpoint", "lake", "waterfall", "meadow", "trail", "heritage", "food"]


def make_spots(n: int, seed: int = 1) -> list[PlannerSpot]:
    rng = random.Random(seed)
    spots = []
    for i in range(n):
        spots.append(
            PlannerSpot(
                id=f"s{i:03d}",
                location=GeoPoint(34.70 + rng.uniform(0, 0.35), 72.25 + rng.uniform(0, 0.45)),
                category=rng.choice(CATEGORIES),
                visit_min=rng.choice([30, 45, 60, 90]),
                credibility=rng.uniform(0.5, 1.0),
                popularity=rng.uniform(0, 1),
                is_hidden=rng.random() < 0.3,
                access_difficulty=rng.randint(1, 5),
                open_min=rng.choice([0, 8 * 60, 9 * 60]),
                close_min=rng.choice([24 * 60, 17 * 60, 18 * 60]),
                entry_fee_pkr=rng.choice([0, 0, 200, 500]),
            )
        )
    return spots


def req(**kw) -> PlannerRequest:
    base = dict(start=MINGORA, days=3, month=6, pace="normal", interests=frozenset({"viewpoint", "lake"}))
    base.update(kw)
    return PlannerRequest(**base)


@pytest.fixture
def opt() -> ItineraryOptimizer:
    return ItineraryOptimizer()


def assert_feasible(plan, spots, request):
    by_id = {s.id: s for s in spots}
    preset = C.PACE_PRESETS[request.pace]
    for day in plan.days:
        assert len(day.stops) <= preset.max_stops_per_day
        last = preset.day_start_min
        for st in day.stops:
            sp = by_id[st.spot_id]
            assert st.arrive_min >= last
            assert st.depart_min <= sp.close_min
            assert st.depart_min <= preset.day_end_min
            assert st.depart_min - max(st.arrive_min, sp.open_min) >= 5
            last = st.depart_min


def test_plan_is_feasible_and_non_empty(opt):
    spots = make_spots(60)
    r = req()
    plan = opt.plan(spots, r)
    assert all(d.stops for d in plan.days)
    assert_feasible(plan, spots, r)
    ids = [sid for d in plan.days for sid in d.spot_ids]
    assert len(ids) == len(set(ids)), "a spot must be visited at most once"
    assert plan.budget is not None and plan.budget.total > 0


def test_locked_present_excluded_absent(opt):
    spots = make_spots(60)
    locked = {spots[5].id, spots[17].id}
    excluded = {spots[0].id, spots[1].id, spots[2].id}
    plan = opt.plan(spots, req(locked_ids=frozenset(locked), excluded_ids=frozenset(excluded)))
    assert locked <= plan.spot_ids
    assert not (excluded & plan.spot_ids)


def test_deterministic_for_same_seed(opt):
    spots = make_spots(60)
    a = opt.plan(spots, req(seed=7))
    b = opt.plan(spots, req(seed=7))
    assert [d.spot_ids for d in a.days] == [d.spot_ids for d in b.days]


def test_reroute_keeps_stability_and_adds_novelty(opt):
    spots = make_spots(80)
    r = req(seed=1)
    first = opt.plan(spots, r)
    prev_ids = first.spot_ids
    previous = PreviousPlan(day_spot_ids=tuple(tuple(d.spot_ids) for d in first.days), stability_ratio=0.5)
    second = opt.plan(spots, req(seed=2), previous=previous)
    new_ids = second.spot_ids
    kept = len(prev_ids & new_ids) / len(prev_ids)
    assert kept >= 0.5 - 1e-9
    assert new_ids - prev_ids, "re-route must introduce at least one new place"
    assert_feasible(second, spots, r)


def test_reroute_single_day_keeps_other_days(opt):
    spots = make_spots(80)
    first = opt.plan(spots, req())
    previous = PreviousPlan(
        day_spot_ids=tuple(tuple(d.spot_ids) for d in first.days), stability_ratio=0.0, only_day=1
    )
    second = opt.plan(spots, req(seed=3), previous=previous)
    assert second.days[0].spot_ids == first.days[0].spot_ids
    assert second.days[2].spot_ids == first.days[2].spot_ids
    assert set(second.days[1].spot_ids) != set(first.days[1].spot_ids)


def test_winter_daylight_cap(opt):
    spots = make_spots(60)
    plan = opt.plan(spots, req(month=1))
    for d in plan.days:
        for st in d.stops:
            assert st.depart_min <= C.WINTER_DAY_END_CAP_MIN


def test_performance_150_spots_5_days(opt):
    spots = make_spots(150, seed=9)
    t0 = time.perf_counter()
    plan = opt.plan(spots, req(days=5, pace="packed"))
    elapsed = time.perf_counter() - t0
    assert sum(len(d.stops) for d in plan.days) > 0
    assert elapsed < 3.0, f"too slow: {elapsed:.2f}s"


def test_invalid_days(opt):
    with pytest.raises(ValueError):
        opt.plan(make_spots(5), req(days=0))
