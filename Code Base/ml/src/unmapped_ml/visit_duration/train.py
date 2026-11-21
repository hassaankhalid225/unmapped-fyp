"""Train M5 visit duration (LightGBM, spot-grouped CV). Goal: MAE <= 15 min (Documentation/06).

    unmapped-ml train-visit-duration                    # data: configs/m5_visit_duration.yaml
    unmapped-ml train-visit-duration --synthetic 8000   # smoke test (never report)

Input CSV: one row per visit with FEATURES + `minutes` + `place_id`. Real rows come from
check-in dwell times (check-in -> next check-in/leave event) and the post-trip survey;
export them from the API DB with scripts in services/api (D5, Documentation/06 §2).
Baseline reported alongside: per-category median.
"""

from __future__ import annotations

import argparse
import json
from datetime import datetime

import numpy as np
import pandas as pd

from unmapped_ml.config import load_config
from unmapped_ml.evaluation.metrics import bootstrap_ci
from unmapped_ml.paths import ROOT, artifact_path
from unmapped_ml.tabular.lgbm import TabularSpec, cross_validate, fit_final, save
from unmapped_ml.visit_duration.features import (
    CATEGORICAL,
    CATEGORIES,
    FEATURES,
    MAX_MINUTES,
    MIN_MINUTES,
    PACES,
    TARGET,
    visit_features,
)

BASE_MIN = {"viewpoint": 40, "lake": 75, "waterfall": 50, "meadow": 90, "trail": 120, "heritage": 60, "religious": 30,
            "food": 60, "market": 60, "park": 60, "adventure": 120, "other": 45}  # fmt: skip


def synthetic(n: int = 8000, seed: int = 0) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    n_places = max(10, n // 20)
    place_cat = rng.choice(CATEGORIES, n_places)
    place_access = rng.integers(1, 6, n_places)
    place_pop = rng.random(n_places)
    place_elev = rng.uniform(700, 3500, n_places)
    rows = []
    for _ in range(n):
        p = int(rng.integers(0, n_places))
        when = datetime(2025, int(rng.integers(1, 13)), int(rng.integers(1, 28)), int(rng.integers(7, 18)))
        pace = PACES[int(rng.choice(3, p=[0.3, 0.5, 0.2]))]
        group = int(rng.integers(1, 9))
        f = visit_features(str(place_cat[p]), access_difficulty=int(place_access[p]), group_size=group, pace=pace, when=when,
                           popularity=float(place_pop[p]), elevation_m=float(place_elev[p]), is_hidden=bool(place_pop[p] < 0.3))  # fmt: skip
        m = BASE_MIN[str(place_cat[p])]
        m *= {"relaxed": 1.3, "normal": 1.0, "packed": 0.75}[pace]
        m *= 1 + 0.05 * (group - 1) + 0.08 * (place_access[p] - 1)
        m *= 1.15 if f["is_weekend"] else 1.0
        m *= 0.85 if when.hour >= 16 else 1.0
        rows.append(
            {
                **f,
                "minutes": float(np.clip(m * rng.lognormal(0, 0.2), MIN_MINUTES, MAX_MINUTES)),
                "place_id": p,
            }
        )
    return pd.DataFrame(rows)


def spec_from(cfg: dict) -> TabularSpec:
    return TabularSpec(
        name="m5_visit_duration", features=FEATURES, target=TARGET, params=cfg["params"], categorical=CATEGORICAL,
        group="place_id", target_transform="log1p", num_boost_round=cfg["num_boost_round"],
        early_stopping_rounds=cfg["early_stopping_rounds"], n_splits=cfg.get("cv_folds", 5),
    )  # fmt: skip


def train(df: pd.DataFrame, cfg: dict):
    df = df[df["minutes"] > 0].copy()
    df[TARGET] = np.log1p(df["minutes"].clip(MIN_MINUTES, MAX_MINUTES))
    spec = spec_from(cfg)
    oof, iters = cross_validate(df, spec)
    pred = np.clip(np.expm1(oof), MIN_MINUTES, MAX_MINUTES)
    actual = df["minutes"].to_numpy()
    # baseline: per-category median computed without the row's own place (leave-place-out)
    base = np.empty(len(df))
    for pid, idx in df.groupby("place_id").indices.items():
        others = df[df["place_id"] != pid]
        med = others.groupby("category")["minutes"].median()
        base[idx] = df.iloc[idx]["category"].map(med).fillna(others["minutes"].median()).to_numpy()
    metrics = {
        "mae_min_model": float(np.mean(np.abs(pred - actual))),
        "mae_min_model_95ci": bootstrap_ci(
            lambda ix: float(np.mean(np.abs(pred[ix] - actual[ix]))), len(actual), n_boot=300
        ),
        "mae_min_category_median": float(np.mean(np.abs(base - actual))),
        "n_visits": len(df),
        "n_places": int(df["place_id"].nunique()),
    }
    return fit_final(df, spec, int(np.mean(iters))), spec, metrics


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="m5_visit_duration")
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
        extra={"min_minutes": MIN_MINUTES, "max_minutes": MAX_MINUTES, "synthetic": bool(a.synthetic)},
    )
    from unmapped_ml.registry import register

    register(
        "m5_visit_duration",
        out / "m5_visit_duration.txt",
        metrics=metrics,
        extra={"synthetic": bool(a.synthetic)},
    )
    print(json.dumps(metrics, indent=2, default=float))


if __name__ == "__main__":
    main()
