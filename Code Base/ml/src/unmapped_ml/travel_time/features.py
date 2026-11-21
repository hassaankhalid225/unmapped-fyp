"""M4 features — computed identically in training and in the API's itinerary planner.

Unit of prediction: an origin->destination leg between two stops (what the optimizer's
duration matrix needs), not an OSM way segment, so every feature is known at planning
time. Target: log(actual_s / osrm_s). Multiplicative errors fit mountain roads better
than additive residuals (a 2x slowdown is the same signal on a 10-min and a 3-h leg).
"""

from __future__ import annotations

import math
from datetime import datetime

VEHICLES: list[str] = ["car", "suv_4x4", "motorbike", "public"]
FEATURES: list[str] = [
    "osrm_s",
    "osrm_m",
    "osrm_kmh",
    "vehicle",
    "month",
    "hour",
    "is_weekend",
    "is_peak_season",
    "start_elev_m",
    "end_elev_m",
    "elev_gain_m",
    "mid_lat",
    "mid_lng",
]
CATEGORICAL = {"vehicle": VEHICLES}
TARGET = "log_ratio"
# predictions are clipped to this range of multipliers on the OSRM duration
MIN_FACTOR, MAX_FACTOR = 0.8, 4.0
PEAK_MONTHS = {5, 6, 7, 8, 12, 1}  # summer tourism + snow tourism (Murree/Malam Jabba)


def od_features(
    osrm_s: float,
    osrm_m: float,
    vehicle: str,
    when: datetime,
    start: tuple[float, float, float | None],
    end: tuple[float, float, float | None],
) -> dict[str, float | str]:
    """start/end = (lat, lng, elevation_m or None)."""
    s_elev = start[2] if start[2] is not None else math.nan
    e_elev = end[2] if end[2] is not None else math.nan
    return {
        "osrm_s": float(osrm_s),
        "osrm_m": float(osrm_m),
        "osrm_kmh": (osrm_m / 1000) / (osrm_s / 3600) if osrm_s > 0 else math.nan,
        "vehicle": vehicle if vehicle in VEHICLES else "car",
        "month": when.month,
        "hour": when.hour,
        "is_weekend": float(when.weekday() >= 5),
        "is_peak_season": float(when.month in PEAK_MONTHS),
        "start_elev_m": s_elev,
        "end_elev_m": e_elev,
        "elev_gain_m": max(0.0, e_elev - s_elev)
        if not (math.isnan(s_elev) or math.isnan(e_elev))
        else math.nan,
        "mid_lat": (start[0] + end[0]) / 2,
        "mid_lng": (start[1] + end[1]) / 2,
    }


def to_seconds(osrm_s: float, log_ratio: float) -> float:
    return osrm_s * min(MAX_FACTOR, max(MIN_FACTOR, math.exp(log_ratio)))
