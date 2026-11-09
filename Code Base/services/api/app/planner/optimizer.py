"""Multi-day TOPTW optimizer: greedy insertion + local search (2-opt, swap).

Design: Documentation/07-Itinerary-Optimizer-Design.md
Node indexing: 0 = trip start, k+1 = spots[k]. Each day starts where the previous day ended.
"""

from __future__ import annotations

import math
import random
from collections.abc import Sequence
from dataclasses import dataclass

from app.planner import constants as C
from app.planner.budget import estimate_budget
from app.planner.matrix import HaversineMatrixProvider, MatrixProvider, TravelMatrix
from app.planner.models import (
    DayPlan,
    GeoPoint,
    Plan,
    PlannedStop,
    PlannerRequest,
    PlannerSpot,
    PreviousPlan,
)
from app.planner.scoring import score_spot


@dataclass(frozen=True, slots=True)
class _DayWindow:
    start: int
    end: int
    max_stops: int
    visit_factor: float


def _day_window(req: PlannerRequest) -> _DayWindow:
    preset = C.PACE_PRESETS.get(req.pace, C.PACE_PRESETS[C.DEFAULT_PACE])
    end = preset.day_end_min
    if req.month in C.WINTER_MONTHS:
        end = min(end, C.WINTER_DAY_END_CAP_MIN)
    return _DayWindow(preset.day_start_min, end, preset.max_stops_per_day, preset.visit_factor)


class _Solver:
    def __init__(
        self,
        spots: Sequence[PlannerSpot],
        scores: list[float],
        matrix: TravelMatrix,
        req: PlannerRequest,
        window: _DayWindow,
        frozen_days: dict[int, list[int]] | None = None,
    ) -> None:
        self.spots = spots
        self.scores = scores
        self.m = matrix
        self.req = req
        self.w = window
        self.visit = [max(5, round(s.visit_min * window.visit_factor)) for s in spots]
        self.routes: list[list[int]] = [[] for _ in range(req.days)]  # spot indices (0-based)
        self.frozen: set[int] = set()
        self.locked: set[int] = set()
        self.protected: set[int] = set()  # kept on re-route; swap must not remove
        for d, route in (frozen_days or {}).items():
            self.routes[d] = list(route)
            self.frozen.add(d)
        self.visited: set[int] = {k for r in self.routes for k in r}

    # ---------------------------------------------------------------- helpers
    def _origin(self, day: int, routes: list[list[int]] | None = None) -> int:
        """Matrix node where `day` starts (0 = trip start)."""
        rs = routes or self.routes
        for d in range(day - 1, -1, -1):
            if rs[d]:
                return rs[d][-1] + 1
        return 0

    def _simulate(self, origin: int, route: Sequence[int]) -> list[tuple[int, int, int]] | None:
        """Return [(arrive, depart, travel_s)] or None if infeasible."""
        if len(route) > self.w.max_stops:
            return None
        t = self.w.start
        prev = origin
        out: list[tuple[int, int, int]] = []
        for k in route:
            node = k + 1
            travel_s = self.m.t(prev, node)
            arrive = t + math.ceil(travel_s / 60)
            sp = self.spots[k]
            start = max(arrive, sp.open_min)
            depart = start + self.visit[k]
            if depart > sp.close_min or depart > self.w.end:
                return None
            out.append((arrive, depart, travel_s))
            t = depart
            prev = node
        return out

    def _day_ok(self, day: int, route: Sequence[int], origin: int | None = None) -> bool:
        o = self._origin(day) if origin is None else origin
        return self._simulate(o, route) is not None

    def _next_day_ok_with_origin(self, day: int, new_last_node: int) -> bool:
        """If `day` ends at a different node, later days must stay feasible."""
        for nd in range(day + 1, self.req.days):
            if self.routes[nd]:
                return self._day_ok(nd, self.routes[nd], origin=new_last_node)
        return True

    def _route_travel(self, origin: int, route: Sequence[int]) -> int:
        prev, total = origin, 0
        for k in route:
            total += self.m.t(prev, k + 1)
            prev = k + 1
        return total

    def _feasible_with(self, day: int, new_route: list[int]) -> bool:
        if not self._day_ok(day, new_route):
            return False
        old_last = self.routes[day][-1] if self.routes[day] else None
        new_last = new_route[-1] if new_route else None
        if old_last != new_last:
            node = (new_last + 1) if new_last is not None else self._origin(day)
            return self._next_day_ok_with_origin(day, node)
        return True

    # --------------------------------------------------------------- insertion
    def _best_insertion(self, k: int) -> tuple[float, int, int] | None:
        """Cheapest feasible (added_minutes, day, pos) for spot k."""
        best: tuple[float, int, int] | None = None
        node = k + 1
        for d in range(self.req.days):
            if d in self.frozen:
                continue
            route = self.routes[d]
            if len(route) >= self.w.max_stops:
                continue
            origin = self._origin(d)
            nodes = [origin] + [x + 1 for x in route]
            for pos in range(len(route) + 1):
                prev = nodes[pos]
                nxt = nodes[pos + 1] if pos + 1 < len(nodes) else None
                added = self.m.t(prev, node) + (
                    self.m.t(node, nxt) - self.m.t(prev, nxt) if nxt is not None else 0
                )
                added_min = added / 60 + self.visit[k]
                if best is not None and added_min >= best[0]:
                    continue
                cand = [*route[:pos], k, *route[pos:]]
                if self._feasible_with(d, cand):
                    best = (added_min, d, pos)
        return best

    def insert_forced(self, ks: Sequence[int], *, lock: bool) -> list[int]:
        """Insert spots that must (try to) appear. Returns those that did not fit."""
        failed: list[int] = []
        for k in sorted(ks, key=lambda x: -self.scores[x]):
            if k in self.visited:
                continue
            ins = self._best_insertion(k)
            if ins is None:
                failed.append(k)
                continue
            _, d, pos = ins
            self.routes[d].insert(pos, k)
            self.visited.add(k)
            self.protected.add(k)
            if lock:
                self.locked.add(k)
        return failed

    def greedy_fill(self, available: Sequence[int]) -> None:
        while True:
            best: tuple[float, int, int, int] | None = None  # ratio, k, d, pos
            for k in available:
                if k in self.visited or self.scores[k] <= 0:
                    continue
                ins = self._best_insertion(k)
                if ins is None:
                    continue
                added_min, d, pos = ins
                ratio = self.scores[k] ** 2 / (added_min + 1)
                if best is None or ratio > best[0]:
                    best = (ratio, k, d, pos)
            if best is None:
                return
            _, k, d, pos = best
            self.routes[d].insert(pos, k)
            self.visited.add(k)

    # ------------------------------------------------------------ local search
    def two_opt(self) -> bool:
        improved = False
        for d in range(self.req.days):
            if d in self.frozen:
                continue
            route = self.routes[d]
            if len(route) < 3:
                continue
            origin = self._origin(d)
            best_cost = self._route_travel(origin, route)
            changed = True
            while changed:
                changed = False
                for i in range(len(route) - 1):
                    for j in range(i + 1, len(route)):
                        cand = route[:i] + route[i : j + 1][::-1] + route[j + 1 :]
                        cost = self._route_travel(origin, cand)
                        if cost + 1 < best_cost and self._feasible_with(d, cand):
                            self.routes[d] = route = cand
                            best_cost = cost
                            changed = improved = True
        return improved

    def swap(self, available: Sequence[int]) -> bool:
        unvisited = sorted(
            (k for k in available if k not in self.visited and self.scores[k] > 0),
            key=lambda x: -self.scores[x],
        )
        for d in range(self.req.days):
            if d in self.frozen:
                continue
            for pos, j in enumerate(list(self.routes[d])):
                if j in self.protected:
                    continue
                for i in unvisited:
                    if self.scores[i] <= self.scores[j] + 1e-9:
                        break
                    cand = list(self.routes[d])
                    cand[pos] = i
                    if self._feasible_with(d, cand):
                        self.routes[d] = cand
                        self.visited.discard(j)
                        self.visited.add(i)
                        return True
        return False

    def solve(self, available: Sequence[int]) -> None:
        self.greedy_fill(available)
        for _ in range(C.MAX_LOCAL_SEARCH_ITERATIONS):
            improved = self.two_opt()
            before = len(self.visited)
            self.greedy_fill(available)
            improved = improved or len(self.visited) > before
            improved = self.swap(available) or improved
            if not improved:
                break

    # ------------------------------------------------------------------ output
    def to_plan(self) -> Plan:
        days: list[DayPlan] = []
        total_s = total_m = 0
        score = 0.0
        hidden = 0
        for d, route in enumerate(self.routes):
            origin = self._origin(d)
            sim = self._simulate(origin, route) or []
            prev = origin
            stops: list[PlannedStop] = []
            for k, (arrive, depart, travel_s) in zip(route, sim, strict=True):
                meters = self.m.d(prev, k + 1)
                stops.append(
                    PlannedStop(
                        spot_id=self.spots[k].id,
                        arrive_min=arrive,
                        depart_min=depart,
                        travel_seconds=travel_s,
                        travel_meters=meters,
                        locked=k in self.locked,
                    )
                )
                total_s += travel_s
                total_m += meters
                score += self.scores[k]
                hidden += int(self.spots[k].is_hidden)
                prev = k + 1
            days.append(DayPlan(day_index=d, stops=stops))
        return Plan(
            days=days,
            total_score=round(score, 2),
            total_travel_seconds=total_s,
            total_travel_meters=total_m,
            hidden_count=hidden,
        )


class ItineraryOptimizer:
    """Public entry point. Stateless; safe to share across requests."""

    def __init__(self, matrix_provider: MatrixProvider | None = None) -> None:
        self.matrix_provider = matrix_provider or HaversineMatrixProvider()

    def plan(
        self,
        spots: Sequence[PlannerSpot],
        req: PlannerRequest,
        previous: PreviousPlan | None = None,
        matrix: TravelMatrix | None = None,
    ) -> Plan:
        if req.days < 1:
            raise ValueError("days must be >= 1")
        spots = [s for s in spots if s.id not in req.excluded_ids][: C.MAX_CANDIDATES]
        index = {s.id: k for k, s in enumerate(spots)}
        if matrix is None:
            points: list[GeoPoint] = [req.start, *[s.location for s in spots]]
            matrix = self.matrix_provider.build(points, req.vehicle_type)

        rng = random.Random(req.seed)
        scores = [score_spot(s, req) for s in spots]
        window = _day_window(req)
        warnings: list[str] = []

        frozen: dict[int, list[int]] = {}
        keep: list[int] = []
        if previous is not None:
            scores = self._reroute_scores(scores, spots, previous, req, rng, index)
            frozen, keep = self._reroute_seeds(previous, req, scores, index, rng)

        all_idx = sorted(range(len(spots)), key=lambda k: spots[k].id)

        def run(extra_excluded: set[int]) -> _Solver:
            solver = _Solver(spots, scores, matrix, req, window, frozen)
            locked = [index[i] for i in req.locked_ids if i in index]
            for k in solver.insert_forced(locked, lock=True):
                warnings.append(f"locked_spot_infeasible:{spots[k].id}")
            solver.insert_forced([k for k in keep if k not in extra_excluded], lock=False)
            solver.solve([k for k in all_idx if k not in extra_excluded])
            return solver

        solver = run(set())

        # Novelty guarantee on re-route (FR-RR-04).
        if previous is not None:
            prev_ids = self._scope_ids(previous)
            excluded: set[int] = set()
            for _ in range(3):
                new_ids = self._scope_ids_from_routes(solver.routes, spots, previous.only_day)
                if new_ids != prev_ids:
                    break
                candidates = [index[i] for i in new_ids if i in index and i not in req.locked_ids]
                if not candidates or len(excluded) + len(new_ids) >= len(spots):
                    break
                excluded.add(min(candidates, key=lambda k: scores[k]))
                solver = run(excluded)

        plan = solver.to_plan()
        plan.warnings.extend(warnings)
        visited_spots = [spots[k] for k in solver.visited]
        plan.budget = estimate_budget(req, visited_spots, plan.total_travel_meters)
        return plan

    # ------------------------------------------------------------- re-routing
    @staticmethod
    def _scope_ids(previous: PreviousPlan) -> set[str]:
        if previous.only_day is not None:
            return set(previous.day_spot_ids[previous.only_day])
        return {i for day in previous.day_spot_ids for i in day}

    @staticmethod
    def _scope_ids_from_routes(
        routes: list[list[int]], spots: Sequence[PlannerSpot], only_day: int | None
    ) -> set[str]:
        days = [routes[only_day]] if only_day is not None else routes
        return {spots[k].id for r in days for k in r}

    def _reroute_scores(
        self,
        scores: list[float],
        spots: Sequence[PlannerSpot],
        previous: PreviousPlan,
        req: PlannerRequest,
        rng: random.Random,
        index: dict[str, int],
    ) -> list[float]:
        out = [s * (1 + rng.uniform(-C.REROUTE_NOISE, C.REROUTE_NOISE)) for s in scores]
        for sid in self._scope_ids(previous):
            k = index.get(sid)
            if k is not None and sid not in req.locked_ids:
                out[k] *= C.REROUTE_DROPPED_PENALTY
        return out

    def _reroute_seeds(
        self,
        previous: PreviousPlan,
        req: PlannerRequest,
        scores: list[float],
        index: dict[str, int],
        rng: random.Random,
    ) -> tuple[dict[int, list[int]], list[int]]:
        frozen: dict[int, list[int]] = {}
        if previous.only_day is not None:
            for d, ids in enumerate(previous.day_spot_ids):
                if d != previous.only_day and d < req.days:
                    frozen[d] = [index[i] for i in ids if i in index]
        scope = [index[i] for i in self._scope_ids(previous) if i in index and i not in req.locked_ids]
        n_keep = math.ceil(max(0.0, min(1.0, previous.stability_ratio)) * len(scope))
        rng.shuffle(scope)  # seeded tie-break
        keep = sorted(scope, key=lambda k: -scores[k])[:n_keep]
        return frozen, keep
