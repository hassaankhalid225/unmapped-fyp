"""M3b safety tier: A (family-safe) / B (caution) / C (experienced only).

Documentation/06 §4 M3: elevation, distance from road, access-difficulty keywords,
seasonal keywords. Ordinal target, reported with macro-F1 and quadratic weighted
kappa (a C spot predicted A is worse than predicted B).

    unmapped-ml train-safety [--synthetic 3000]
"""

from __future__ import annotations

import argparse
import json

import numpy as np
import pandas as pd
from sklearn.metrics import cohen_kappa_score, f1_score

from unmapped_ml.config import load_config
from unmapped_ml.paths import ROOT, artifact_path
from unmapped_ml.tabular.lgbm import TabularSpec, cross_validate, fit_final, save
from unmapped_ml.text.normalize import normalize

TIERS: tuple[str, ...] = ("A", "B", "C")
SAFETY_FEATURES: list[str] = [
    "elevation_m",
    "distance_from_road_m",
    "access_difficulty",
    "slope_pct",
    "hazard_keyword_score",
    "seasonal_keyword_score",
    "near_river",
    "hazard_alerts_5km_365d",
    "credibility",
]

HAZARD_WORDS = {
    "slippery", "steep", "landslide", "dangerous", "khatarnak", "fisalna", "fislan", "cliff", "khai",
    "exposed", "loose rocks", "flash flood", "sailab", "glacier", "crevasse", "no signal", "signal nahi",
    "خطرناک", "پھسلن", "لینڈ سلائیڈ", "سیلاب",
}  # fmt: skip
SEASONAL_WORDS = {
    "snow",
    "barf",
    "barfbari",
    "winter",
    "sardi",
    "monsoon",
    "barish",
    "ice",
    "برف",
    "سردی",
    "بارش",
}


def keyword_scores(snippets: list[str]) -> dict[str, float]:
    text = " ".join(normalize(s) for s in snippets)
    raw = " ".join(snippets)

    def score(words: set[str]) -> float:
        return min(1.0, sum(1 for w in words if w in text or w in raw) / 3)

    return {"hazard_keyword_score": score(HAZARD_WORDS), "seasonal_keyword_score": score(SEASONAL_WORDS)}


def synthetic(n: int = 2000, seed: int = 0) -> pd.DataFrame:
    """Never report these numbers — smoke tests only."""
    rng = np.random.default_rng(seed)
    elev = rng.uniform(800, 4200, n)
    road = rng.gamma(1.5, 1500, n)
    access = np.clip(np.round(1 + road / 2500 + (elev - 1500) / 1200 + rng.normal(0, 0.6, n)), 1, 5)
    slope = np.clip(rng.normal(8 + 6 * access, 6), 0, 80)
    hazard = np.clip(rng.beta(1, 5, n) + 0.12 * (access - 1), 0, 1)
    seasonal = np.clip(rng.beta(1, 4, n) + (elev > 2800) * 0.3, 0, 1)
    river = (rng.random(n) < 0.25).astype(float)
    alerts = rng.poisson(0.3 + 0.6 * river + 0.4 * (elev > 3000))
    risk = (
        0.8 * (access - 1)
        + 1.5 * hazard
        + 0.6 * seasonal
        + 0.0004 * (elev - 1500)
        + 0.4 * alerts
        + rng.normal(0, 0.5, n)
    )
    tier = np.digitize(risk, [1.3, 2.8])
    return pd.DataFrame(
        {
            "elevation_m": elev, "distance_from_road_m": road, "access_difficulty": access, "slope_pct": slope,
            "hazard_keyword_score": hazard, "seasonal_keyword_score": seasonal, "near_river": river,
            "hazard_alerts_5km_365d": alerts, "credibility": rng.uniform(0.3, 1, n), "safety_tier": tier,
            "spot_id": np.arange(n),
        }
    )  # fmt: skip


def train(df: pd.DataFrame, cfg: dict):
    df = df.copy()
    if df["safety_tier"].dtype == object:
        df["safety_tier"] = df["safety_tier"].map(TIERS.index)
    spec = TabularSpec(
        name="m3_safety",
        features=SAFETY_FEATURES,
        target="safety_tier",
        params={**cfg["params"], "objective": "multiclass", "num_class": len(TIERS)},
        monotone={},
        group=cfg.get("group") if cfg.get("group") in df else None,
        num_boost_round=cfg["num_boost_round"],
        early_stopping_rounds=cfg["early_stopping_rounds"],
        stratify=True,
    )
    if spec.group is None:
        df["_g"] = np.arange(len(df))
        spec.group = "_g"
    oof, iters = cross_validate(df, spec)
    oof = oof.reshape(len(df), -1) if oof.ndim == 1 else oof
    y = df["safety_tier"].to_numpy().astype(int)
    pred = oof.argmax(1)
    metrics = {
        "macro_f1": float(f1_score(y, pred, average="macro")),
        "qwk": float(cohen_kappa_score(y, pred, weights="quadratic")),
        "c_predicted_as_a": int(((y == 2) & (pred == 0)).sum()),
        "n": len(y),
    }
    return fit_final(df, spec, int(np.mean(iters))), spec, metrics


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="m3_credibility")
    ap.add_argument("--synthetic", type=int)
    a = ap.parse_args()
    cfg = load_config(a.config)["safety"]
    df = synthetic(a.synthetic) if a.synthetic else pd.read_csv(ROOT / cfg["data"])
    booster, spec, metrics = train(df, cfg)
    out = artifact_path(cfg["output_dir"])
    save(booster, spec, out, metrics=metrics, extra={"tiers": list(TIERS), "synthetic": bool(a.synthetic)})
    from unmapped_ml.registry import register

    register("m3_safety", out / "m3_safety.txt", metrics=metrics, extra={"synthetic": bool(a.synthetic)})
    print(json.dumps(metrics, indent=2))


if __name__ == "__main__":
    main()
