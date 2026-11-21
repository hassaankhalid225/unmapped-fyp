"""M5 features — shared by training and the API planner. Target: log1p(minutes)."""

from __future__ import annotations

import math
from datetime import datetime

CATEGORIES: list[str] = [
    "viewpoint", "lake", "waterfall", "meadow", "trail", "heritage", "religious",
    "food", "market", "park", "adventure", "other",
]  # fmt: skip
PACES: list[str] = ["relaxed", "normal", "packed"]
FEATURES: list[str] = [
    "category",
    "access_difficulty",
    "group_size",
    "pace",
    "month",
    "is_weekend",
    "arrival_hour",
    "popularity",
    "elevation_m",
    "is_hidden",
]
CATEGORICAL = {"category": CATEGORIES, "pace": PACES}
TARGET = "log_minutes"
MIN_MINUTES, MAX_MINUTES = 10, 360


def visit_features(
    category: str,
    *,
    access_difficulty: int | None,
    group_size: int,
    pace: str,
    when: datetime,
    popularity: float | None = None,
    elevation_m: float | None = None,
    is_hidden: bool = False,
) -> dict[str, float | str]:
    return {
        "category": category if category in CATEGORIES else "other",
        "access_difficulty": float(access_difficulty) if access_difficulty else math.nan,
        "group_size": float(group_size),
        "pace": pace if pace in PACES else "normal",
        "month": when.month,
        "is_weekend": float(when.weekday() >= 5),
        "arrival_hour": when.hour,
        "popularity": float(popularity) if popularity is not None else math.nan,
        "elevation_m": float(elevation_m) if elevation_m is not None else math.nan,
        "is_hidden": float(is_hidden),
    }


def to_minutes(log_minutes: float) -> int:
    return round(min(MAX_MINUTES, max(MIN_MINUTES, math.expm1(log_minutes))))
