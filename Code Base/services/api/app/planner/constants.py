"""Planner tuning constants — the ONLY place to change optimizer behaviour.

Units: minutes for clock times, seconds for durations, metres for distance, km/h for speed.
See Documentation/07-Itinerary-Optimizer-Design.md.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import time
from typing import Final


@dataclass(frozen=True, slots=True)
class PacePreset:
    day_start_min: int  # minutes after midnight
    day_end_min: int
    max_stops_per_day: int
    visit_factor: float


PACE_PRESETS: Final[dict[str, PacePreset]] = {
    "relaxed": PacePreset(day_start_min=9 * 60, day_end_min=18 * 60, max_stops_per_day=4, visit_factor=1.25),
    "normal": PacePreset(
        day_start_min=8 * 60 + 30, day_end_min=18 * 60 + 30, max_stops_per_day=6, visit_factor=1.0
    ),
    "packed": PacePreset(
        day_start_min=7 * 60 + 30, day_end_min=19 * 60 + 30, max_stops_per_day=8, visit_factor=0.85
    ),
}
DEFAULT_PACE: Final = "normal"

# Short winter daylight in the mountains (Dec, Jan, Feb).
WINTER_MONTHS: Final[frozenset[int]] = frozenset({12, 1, 2})
WINTER_DAY_END_CAP_MIN: Final = 17 * 60 + 30

# ---- Scoring -------------------------------------------------------------
SCORE_WEIGHTS: Final[dict[str, float]] = {
    "interest": 40.0,
    "credibility": 25.0,
    "popularity": 15.0,
    "hidden": 20.0,
    "access_penalty": 25.0,
}
INTEREST_MISMATCH_FACTOR: Final = 0.3
MIN_CREDIBILITY_FOR_HIDDEN: Final = 0.6

# Access difficulty (1..5) above which a vehicle is penalised.
VEHICLE_MAX_COMFORT_ACCESS: Final[dict[str, int]] = {
    "car": 3,
    "suv_4x4": 5,
    "motorbike": 4,
    "public": 2,
}

# Local clock time the ML models (M4 travel time, M5 visit duration) assume for a trip day.
ML_PLANNING_TIME: Final = time(10, 0)

# ---- Travel model (fallback when OSRM is unavailable) --------------------
ROAD_FACTOR: Final = 1.35  # road distance / great-circle distance in hills
VEHICLE_SPEED_KMH: Final[dict[str, float]] = {
    "car": 38.0,
    "suv_4x4": 34.0,
    "motorbike": 36.0,
    "public": 28.0,
}
DEFAULT_VEHICLE: Final = "car"

# ---- Search --------------------------------------------------------------
MAX_LOCAL_SEARCH_ITERATIONS: Final = 25
TRAVEL_TIME_PENALTY_PER_MIN: Final = 0.05  # lambda in the objective
MAX_CANDIDATES: Final = 150

# ---- Re-route ------------------------------------------------------------
DEFAULT_STABILITY_RATIO: Final = 0.5
REROUTE_DROPPED_PENALTY: Final = 0.55  # score multiplier for previous-but-not-kept spots
REROUTE_NOISE: Final = 0.08  # +/- relative noise for diversity

# ---- Budget (PKR) — review monthly ---------------------------------------
FUEL_PRICE_PKR_PER_L: Final = 398  # petrol, Oct 2026 (ProPakistani); update with OGRA fortnightly revisions
FUEL_L_PER_KM: Final[dict[str, float]] = {"car": 0.08, "suv_4x4": 0.12, "motorbike": 0.035, "public": 0.0}
PUBLIC_TRANSPORT_PKR_PER_KM: Final = 9
FOOD_PER_PERSON_PER_DAY: Final[dict[str, int]] = {"low": 1500, "mid": 3000, "high": 6000}
STAY_PER_NIGHT: Final[dict[str, int]] = {"low": 4000, "mid": 9000, "high": 22000}
DEFAULT_PEOPLE: Final = 1
