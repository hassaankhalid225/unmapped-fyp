"""Train M4 travel-time correction (LightGBM, trip-grouped CV).

    unmapped-ml train-travel-time                     # data: configs/m4_travel_time.yaml
    unmapped-ml train-travel-time --synthetic 20000   # smoke test (never report)

Input CSV: one row per leg with FEATURES + `actual_s` + `trip_id`
(build it from GPS traces with travel_time/traces.py). Target target is computed here.
Report: MAE/MAPE of OSRM alone vs OSRM x model (goal: MAPE down >= 30 %, Documentation/06).
"""

from __future__ import annotations

import argparse
import json
from datetime import datetime

import numpy as np
import pandas as pd

from unmapped_ml.config import load_config
from unmapped_ml.evaluation.metrics import bootstrap_ci, mape
from unmapped_ml.paths import ROOT, artifact_path
from unmapped_ml.tabular.lgbm import TabularSpec, cross_validate, fit_final, save
from unmapped_ml.travel_time.features import (
    CATEGORICAL,
    FEATURES,
    MAX_FACTOR,
    MIN_FACTOR,
    TARGET,
    VEHICLES,
    od_features,
)


def synthetic(n: int = 20000, seed: int = 0) -> pd.DataFrame:
    """Simulated mountain legs: OSRM is optimistic on climbs, in monsoon/snow months,
    at peak-season weekends (Murree jams) and at night. Smoke tests only."""
    rng = np.random.default_rng(seed)
    rows = []
    n_trips = max(1, n // 6)
    for i in range(n):
        trip = rng.integers(0, n_trips)
        when = datetime(2025, int(rng.integers(1, 13)), int(rng.integers(1, 28)), int(rng.integers(5, 22)))
        lat, lng = (
            (34.8 + rng.normal(0, 0.2), 72.4 + rng.normal(0, 0.2))
            if rng.random() < 0.5
            else (33.95 + rng.normal(0, 0.08), 73.4 + rng.normal(0, 0.05))
        )
        s_elev = float(rng.uniform(700, 2600))
        e_elev = float(np.clip(s_elev + rng.normal(150, 500), 500, 3500))
        meters = float(rng.gamma(2.0, 9000))
        vehicle = VEHICLES[int(rng.integers(0, 4))]
        osrm_s = meters / (rng.uniform(35, 60) / 3.6)
        f = od_features(osrm_s, meters, vehicle, when, (lat, lng + 0.1, s_elev), (lat + 0.05, lng, e_elev))
        gain = max(0.0, e_elev - s_elev)
        factor = 1.05 + 0.00025 * gain + 0.08 * (meters < 8000)
        factor *= {"car": 1.0, "suv_4x4": 0.95, "motorbike": 0.92, "public": 1.3}[vehicle]
        factor *= 1.25 if when.month in (7, 8) else 1.0  # monsoon
        factor *= (
            1.0 + 0.0003 * max(0.0, max(s_elev, e_elev) - 1800) if when.month in (12, 1, 2) else 1.0
        )  # snow
        factor *= (
            1.35 if f["is_peak_season"] and f["is_weekend"] and f["mid_lng"] > 73.2 else 1.0
        )  # Murree jams
        factor *= 1.15 if when.hour >= 19 or when.hour <= 5 else 1.0
        actual = osrm_s * float(np.clip(factor * rng.lognormal(0, 0.12), MIN_FACTOR, MAX_FACTOR))
        rows.append({**f, "actual_s": actual, "trip_id": int(trip)})
    return pd.DataFrame(rows)


def spec_from(cfg: dict) -> TabularSpec:
    return TabularSpec(
        name="m4_travel_time",
        features=FEATURES,
        target=TARGET,
        params=cfg["params"],
        categorical=CATEGORICAL,
        group="trip_id",
        target_transform="log_ratio",
        num_boost_round=cfg["num_boost_round"],
        early_stopping_rounds=cfg["early_stopping_rounds"],
        n_splits=cfg.get("cv_folds", 5),
    )


def train(df: pd.DataFrame, cfg: dict):
    df = df[(df["osrm_s"] > 0) & (df["actual_s"] > 0)].copy()
    df[TARGET] = np.log(df["actual_s"] / df["osrm_s"])
    spec = spec_from(cfg)
    oof, iters = cross_validate(df, spec)
    pred_s = df["osrm_s"].to_numpy() * np.clip(np.exp(oof), MIN_FACTOR, MAX_FACTOR)
    actual, osrm = df["actual_s"].to_numpy(), df["osrm_s"].to_numpy()
    m_model, m_osrm = mape(actual, pred_s), mape(actual, osrm)
    metrics = {
        "mape_osrm": m_osrm,
        "mape_model": m_model,
        "mape_reduction": 1 - m_model / m_osrm if m_osrm else None,
        "mape_model_95ci": bootstrap_ci(lambda ix: mape(actual[ix], pred_s[ix]), len(actual), n_boot=300),
        "mae_s_osrm": float(np.mean(np.abs(osrm - actual))),
        "mae_s_model": float(np.mean(np.abs(pred_s - actual))),
        "n_legs": len(df),
        "n_trips": int(df["trip_id"].nunique()),
    }
    return fit_final(df, spec, int(np.mean(iters))), spec, metrics


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="m4_travel_time")
    ap.add_argument("--synthetic", type=int)
    a = ap.parse_args()
    cfg = load_config(a.config)
    df = synthetic(a.synthetic) if a.synthetic else pd.read_csv(ROOT / cfg["data"])
    booster, spec, metrics = train(df, cfg)
    out = artifact_path(cfg["output_dir"])
    save(
        booster,
        spec,
        out,
        metrics=metrics,
        extra={"min_factor": MIN_FACTOR, "max_factor": MAX_FACTOR, "synthetic": bool(a.synthetic)},
    )
    from unmapped_ml.registry import register

    register(
        "m4_travel_time", out / "m4_travel_time.txt", metrics=metrics, extra={"synthetic": bool(a.synthetic)}
    )
    print(json.dumps(metrics, indent=2, default=float))


if __name__ == "__main__":
    main()
