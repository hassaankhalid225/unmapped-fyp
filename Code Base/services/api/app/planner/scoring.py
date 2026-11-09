"""Spot scoring (0..100). Weights live in constants.SCORE_WEIGHTS."""

from __future__ import annotations

from app.planner import constants as C
from app.planner.models import PlannerRequest, PlannerSpot


def access_penalty(spot: PlannerSpot, vehicle_type: str) -> float:
    comfort = C.VEHICLE_MAX_COMFORT_ACCESS.get(vehicle_type, 3)
    over = max(0, spot.access_difficulty - comfort)
    return min(1.0, over / 2)


def score_spot(spot: PlannerSpot, req: PlannerRequest) -> float:
    w = C.SCORE_WEIGHTS
    interest = 1.0 if (not req.interests or spot.category in req.interests) else C.INTEREST_MISMATCH_FACTOR
    hidden = 1.0 if (spot.is_hidden and spot.credibility >= C.MIN_CREDIBILITY_FOR_HIDDEN) else 0.0
    raw = (
        w["interest"] * interest
        + w["credibility"] * spot.credibility
        + w["popularity"] * spot.popularity
        + w["hidden"] * hidden
        - w["access_penalty"] * access_penalty(spot, req.vehicle_type)
    )
    max_raw = w["interest"] + w["credibility"] + w["popularity"] + w["hidden"]
    return max(0.0, 100.0 * raw / max_raw)
