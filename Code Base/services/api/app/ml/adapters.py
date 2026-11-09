"""Model adapters with safe fallbacks.

The API must work before any model is trained, so every adapter has a deterministic
fallback. When an artifact exists in settings.ml_artifacts_dir it is loaded lazily.
"""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import ClassVar

from app.core.config import settings
from app.core.logging import logger

# Category medians (minutes) — fallback for M5 until trained.
VISIT_DURATION_FALLBACK = {
    "viewpoint": 40,
    "lake": 75,
    "waterfall": 50,
    "meadow": 90,
    "trail": 120,
    "heritage": 60,
    "religious": 30,
    "food": 60,
    "market": 60,
    "park": 60,
    "adventure": 120,
    "other": 45,
}


class TravelTimeCorrector:
    """M4: corrects OSRM durations for mountain roads. Fallback = identity x vehicle factor."""

    VEHICLE_FACTOR: ClassVar[dict[str, float]] = {
        "car": 1.15,
        "suv_4x4": 1.1,
        "motorbike": 1.05,
        "public": 1.35,
    }

    def __init__(self, model=None, version: str = "fallback") -> None:
        self.model = model
        self.version = version

    def correct(self, seconds: list[list[int]], meters: list[list[int]], vehicle: str) -> list[list[int]]:
        f = self.VEHICLE_FACTOR.get(vehicle, 1.15)
        if self.model is None:
            return [[int(s * f) for s in row] for row in seconds]
        import numpy as np  # optional dependency (extras: ml)

        flat_s = np.array(seconds, dtype=float).ravel()
        flat_m = np.array(meters, dtype=float).ravel()
        feats = np.column_stack(
            [flat_s, flat_m, np.full_like(flat_s, list(self.VEHICLE_FACTOR).index(vehicle))]
        )
        residual = self.model.predict(feats)
        out = np.maximum(flat_s, flat_s + residual).reshape(len(seconds), -1)
        return out.astype(int).tolist()


class VisitDurationPredictor:
    """M5: predicts minutes per visit. Fallback = stored value or category median."""

    def __init__(self, model=None, version: str = "fallback") -> None:
        self.model = model
        self.version = version

    def predict(self, category: str, stored_minutes: int | None) -> int:
        if stored_minutes:
            return stored_minutes
        return VISIT_DURATION_FALLBACK.get(category, 45)


def _load_lgbm(name: str):
    path = Path(settings.ml_artifacts_dir) / f"{name}.txt"
    if not path.exists():
        return None
    try:
        import lightgbm as lgb

        logger.info("ml_model_loaded", name=name, path=str(path))
        return lgb.Booster(model_file=str(path))
    except Exception as e:
        logger.warning("ml_model_load_failed", name=name, error=str(e))
        return None


@lru_cache
def travel_time_corrector() -> TravelTimeCorrector:
    m = _load_lgbm("m4_travel_time")
    return TravelTimeCorrector(m, "m4" if m else "fallback")


@lru_cache
def visit_duration_predictor() -> VisitDurationPredictor:
    m = _load_lgbm("m5_visit_duration")
    return VisitDurationPredictor(m, "m5" if m else "fallback")
