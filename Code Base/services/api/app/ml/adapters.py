"""Model adapters with safe fallbacks (Documentation/06 §5).

The API must work before any model is trained, so every adapter has a deterministic
fallback. Trained models are found through `<ml_artifacts_dir>/registry.json` (written
by `Code Base/ml`), loaded lazily once per process, and every prediction can report
its `version`. Feature builders are imported from the `unmapped_ml` package that the
API image installs, so training and serving share one implementation (no drift).

Only cheap LightGBM models run online (M4 travel time, M5 visit duration). M1-M3 run
in the offline discovery batch (`unmapped-ml discover`).
"""

from __future__ import annotations

import json
import math
from datetime import UTC, datetime
from functools import lru_cache
from pathlib import Path
from typing import Any, ClassVar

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


def _artifacts() -> Path:
    return Path(settings.ml_artifacts_dir)


def _registry() -> dict[str, Any]:
    p = _artifacts() / "registry.json"
    try:
        return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}
    except (OSError, ValueError) as e:
        logger.warning("ml_registry_unreadable", error=str(e))
        return {}


def _load_lgbm(model_id: str) -> tuple[Any, dict[str, Any]] | None:
    """(booster, meta) for a registered LightGBM model, or None (-> fallback)."""
    entry = _registry().get(model_id)
    path = _artifacts() / entry["path"] if entry else _artifacts() / "tabular" / f"{model_id}.txt"
    if not path.exists():
        return None
    try:
        import lightgbm as lgb

        meta_path = path.with_name(path.stem + ".meta.json")
        meta = json.loads(meta_path.read_text(encoding="utf-8")) if meta_path.exists() else {}
        booster = lgb.Booster(model_file=str(path))
        meta["synthetic"] = bool(meta.get("synthetic") or (entry or {}).get("synthetic"))
        if meta["synthetic"]:
            logger.warning("ml_model_trained_on_synthetic_data", model=model_id)
        logger.info("ml_model_loaded", model=model_id, version=meta.get("version"), path=str(path))
        return booster, meta
    except Exception as e:  # missing extra, corrupt file, version mismatch
        logger.warning("ml_model_load_failed", model=model_id, error=str(e))
        return None


def _encode(meta: dict[str, Any], rows: list[dict[str, Any]]) -> Any:
    """Same encoding as unmapped_ml.tabular.lgbm.encode, without pandas."""
    import numpy as np

    cats = meta.get("categorical", {})
    vocab = {c: {v: i for i, v in enumerate(vals)} for c, vals in cats.items()}
    x = np.empty((len(rows), len(meta["features"])), dtype=float)
    for i, r in enumerate(rows):
        for j, f in enumerate(meta["features"]):
            v = r.get(f)
            if f in vocab:
                x[i, j] = vocab[f].get(str(v), -1)
            else:
                x[i, j] = math.nan if v is None else float(v)
    return x


class TravelTimeCorrector:
    """M4: corrects OSRM durations for mountain roads. Fallback = OSRM x vehicle factor."""

    VEHICLE_FACTOR: ClassVar[dict[str, float]] = {
        "car": 1.15,
        "suv_4x4": 1.1,
        "motorbike": 1.05,
        "public": 1.35,
    }

    def __init__(
        self, model: Any = None, meta: dict[str, Any] | None = None, version: str = "fallback"
    ) -> None:
        self.model = model
        self.meta = meta or {}
        self.version = version

    def correct(
        self,
        seconds: list[list[int]],
        meters: list[list[int]],
        vehicle: str,
        *,
        points: list[tuple[float, float]] | None = None,
        when: datetime | None = None,
    ) -> list[list[int]]:
        f = self.VEHICLE_FACTOR.get(vehicle, 1.15)
        if self.model is None or points is None or len(points) != len(seconds):
            return [[int(s * f) for s in row] for row in seconds]
        try:
            from unmapped_ml.travel_time.features import od_features
        except ImportError:
            return [[int(s * f) for s in row] for row in seconds]
        when = when or datetime.now(UTC)
        lo, hi = self.meta.get("min_factor", 0.8), self.meta.get("max_factor", 4.0)
        cells, rows = [], []
        for i, row in enumerate(seconds):
            for j, s in enumerate(row):
                if i != j and s > 0:
                    cells.append((i, j))
                    a, b = points[i], points[j]
                    rows.append(
                        od_features(s, meters[i][j], vehicle, when, (a[0], a[1], None), (b[0], b[1], None))
                    )
        out = [list(r) for r in seconds]
        # A model without real trips behind it may warn of slower roads, but must never
        # promise a faster mountain drive than the fallback.
        floor = f if self.meta.get("synthetic") else 0.0
        if rows:
            preds = self.model.predict(_encode(self.meta, rows))
            for (i, j), lr in zip(cells, preds, strict=True):
                out[i][j] = int(seconds[i][j] * max(floor, min(hi, max(lo, math.exp(float(lr))))))
        return out


class VisitDurationPredictor:
    """M5: predicts minutes per visit. Fallback = stored value, then category median."""

    def __init__(
        self, model: Any = None, meta: dict[str, Any] | None = None, version: str = "fallback"
    ) -> None:
        self.model = model
        self.meta = meta or {}
        self.version = version

    def predict(
        self,
        category: str,
        stored_minutes: int | None,
        *,
        access_difficulty: int | None = None,
        popularity: float | None = None,
        is_hidden: bool = False,
        group_size: int = 2,
        pace: str = "normal",
        when: datetime | None = None,
    ) -> int:
        if self.model is not None:
            try:
                from unmapped_ml.visit_duration.features import to_minutes, visit_features

                row = visit_features(
                    category,
                    access_difficulty=access_difficulty,
                    group_size=group_size,
                    pace=pace,
                    when=when or datetime.now(UTC),
                    popularity=popularity,
                    is_hidden=is_hidden,
                )
                return to_minutes(float(self.model.predict(_encode(self.meta, [row]))[0]))
            except Exception as e:  # never break trip generation because of a model
                logger.warning("m5_predict_failed", error=str(e))
        if stored_minutes:
            return stored_minutes
        return VISIT_DURATION_FALLBACK.get(category, 45)


@lru_cache
def travel_time_corrector() -> TravelTimeCorrector:
    loaded = _load_lgbm("m4_travel_time")
    if loaded is None:
        return TravelTimeCorrector()
    model, meta = loaded
    return TravelTimeCorrector(model, meta, meta.get("version", "m4"))


@lru_cache
def visit_duration_predictor() -> VisitDurationPredictor:
    loaded = _load_lgbm("m5_visit_duration")
    if loaded is None:
        return VisitDurationPredictor()
    model, meta = loaded
    return VisitDurationPredictor(model, meta, meta.get("version", "m5"))


def model_status() -> dict[str, Any]:
    """What is registered vs. what the running process actually serves (admin/ops view)."""
    reg = _registry()
    serving = {
        "m4_travel_time": travel_time_corrector().version,
        "m5_visit_duration": visit_duration_predictor().version,
    }
    return {
        "artifacts_dir": str(_artifacts()),
        "registered": {
            k: {
                "version": v.get("version"),
                "created_at": v.get("created_at"),
                "metrics": v.get("metrics", {}),
                "synthetic": bool(v.get("synthetic")),
            }
            for k, v in reg.items()
        },
        "serving": serving,
    }
