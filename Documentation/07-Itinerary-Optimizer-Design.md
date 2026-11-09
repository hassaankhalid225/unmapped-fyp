# Itinerary Optimizer Design

Code: `Code Base/services/api/app/planner/`. Tests: `Code Base/services/api/tests/planner/`.
Tuning constants: `planner/constants.py` (the only place to change them).

## 1. Problem formulation

A multi-day **Team Orienteering Problem with Time Windows (TOPTW)**, where each "team member" is one day:

- Nodes: trip start `s` and candidate spots `i ∈ N`, each with a score `p_i`, visit duration `v_i` and time window `[o_i, c_i]`.
- Travel time `t_ij` (OSRM + M4 correction) and distance `d_ij`.
- Day `k ∈ {0..D−1}` starts at the end node of day `k−1` (overnight near the last stop). Day 0 starts at `s`. Each day has a window `[T_start, T_end]` and at most `max_stops` stops.
- **Maximise** Σ p_i over visited spots, minus λ · total travel time.
- Constraints: each spot visited at most once; arrive ≤ c_i (wait if early until o_i); depart ≤ T_end; locked spots must be visited; excluded spots are never visited.

TOPTW is NP-hard. For n ≤ 150 an insertion heuristic with local search gives near-optimal results in < 0.5 s (Vansteenwegen et al., 2009 ILS for TOPTW). This is the design used here.

## 2. Scoring (`planner/scoring.py`)

```
p_i = w_interest · interest_match(i, user)       # 1 if category ∈ interests else 0.3
    + w_cred     · credibility_i
    + w_pop      · popularity_i
    + w_hidden   · [is_hidden_i]                  # discovery bonus
    − w_access   · access_penalty(i, vehicle)     # difficulty 4–5 with car → penalty
```
Weights live in `constants.py` (`SCORE_WEIGHTS`). Scores are scaled to 0–100.

## 3. Algorithm (`planner/optimizer.py`)

```
1. Pre-filter: verified, in-season, not hazard-blocked, not excluded.
2. Seed locked spots: insert each locked spot at the cheapest feasible (day, position).
3. Seed kept spots (re-route only, §5).
4. Greedy insertion loop:
     for every unvisited spot i, every day k, every position:
        if feasible(k with i at pos): ratio = p_i² / Δtime
     insert the best ratio; repeat until no feasible insertion.
5. Local search (until no improvement or MAX_ITER):
     a. 2-opt inside each day (reduces travel time → frees time)
     b. re-run insertion
     c. swap: replace a visited unlocked spot j with an unvisited i if p_i > p_j and feasible
6. Compute times (arrive, wait, depart), travel distance/time per leg.
```
Feasibility is checked by forward simulation of the day: `O(len(day))`.
Complexity: O(n² · D · L) per insertion pass. That is about 10⁶ ops for n=150, D=5, L=8.

## 4. Pace presets (`constants.PACE_PRESETS`)

| Pace | Day window | Max stops/day | Visit duration factor |
|---|---|---|---|
| relaxed | 09:00–18:00 | 4 | 1.25 |
| normal | 08:30–18:30 | 6 | 1.0 |
| packed | 07:30–19:30 | 8 | 0.85 |

Daylight cap: in Dec–Feb, `T_end = min(T_end, 17:30)` for hilly regions.

## 5. Re-route with plan stability (FR-RR-03)

Input: the previous plan `P`, `stability_ratio r`, `locked L`, `excluded X`, `seed`.

1. `P' = P \ (L ∪ X)`.
2. `keep = top-⌈r·|P'|⌉ of P'` by score, with seeded random tie-break among near-equal scores.
3. Kept spots are seeded like locked spots (soft: they are dropped if they become infeasible).
4. Spots in `P' \ keep` get a **novelty penalty** (score × `REROUTE_DROPPED_PENALTY`) so new spots win.
5. Seeded noise of ±`REROUTE_NOISE` is added to scores for diversity.
6. Guarantee novelty: if the new plan equals `P`, force-exclude the lowest-score unlocked spot and re-solve.

Metric reported in the paper: **plan stability** = Jaccard(previous, new) and **novelty** = |new \ previous|.

## 6. Travel-time provider (`planner/matrix.py`)

`MatrixProvider` protocol, with two implementations:
- `HaversineMatrixProvider`: great-circle distance × `ROAD_FACTOR` / `VEHICLE_SPEED_KMH`. Used for tests and as an offline fallback.
- `OsrmMatrixProvider` (in `app/integrations/osrm.py`): `/table` call, then M4 correction, cached in Redis.

## 7. Budget estimator (`planner/budget.py`)

`fuel = km × FUEL_L_PER_KM[vehicle] × FUEL_PRICE_PKR`, `entry = Σ fees`, `food = days × FOOD_PER_DAY[band] × people`, `stay = (days−1) × STAY_PER_NIGHT[band]`. All prices are in `constants.py` and need monthly updates.

## 8. Tests
- Feasibility: no day exceeds its window; every arrival is ≤ the spot's close time.
- Locked spots always present; excluded never present.
- Determinism: same seed gives the same plan.
- Re-route: Jaccard ≥ r − ε, and at least one new spot when available.
- Performance: n=150, D=5 runs in < 1 s on CI.
