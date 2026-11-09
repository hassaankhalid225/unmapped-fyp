"""Train M3 (LightGBM with monotone constraints). Usage: python -m unmapped_ml.credibility.train"""

from __future__ import annotations

import json
from pathlib import Path

import lightgbm as lgb
import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import train_test_split

from unmapped_ml.config import load_config
from unmapped_ml.credibility.features import FEATURES
from unmapped_ml.paths import ROOT


def train(df: pd.DataFrame, cfg: dict) -> tuple[lgb.Booster, dict]:
    X, y = df[FEATURES], df[cfg["target"]].astype(int)
    X_tr, X_te, y_tr, y_te = train_test_split(
        X, y, test_size=0.2, random_state=cfg["params"]["seed"], stratify=y
    )
    X_tr, X_va, y_tr, y_va = train_test_split(
        X_tr, y_tr, test_size=0.2, random_state=cfg["params"]["seed"], stratify=y_tr
    )
    params = dict(
        cfg["params"], verbose=-1, monotone_constraints=[cfg.get("monotone", {}).get(f, 0) for f in FEATURES]
    )
    booster = lgb.train(
        params,
        lgb.Dataset(X_tr, y_tr),
        num_boost_round=cfg["num_boost_round"],
        valid_sets=[lgb.Dataset(X_va, y_va)],
        callbacks=[lgb.early_stopping(cfg["early_stopping_rounds"], verbose=False)],
    )
    p = booster.predict(X_te)
    metrics = {"auc": float(roc_auc_score(y_te, p)), "n_train": len(X_tr), "n_test": len(X_te)}
    return booster, metrics


def main() -> None:
    cfg = load_config("m3_credibility")
    df = pd.read_csv(ROOT / cfg["data"])
    booster, metrics = train(df, cfg)
    out = ROOT / cfg["output"]
    out.parent.mkdir(parents=True, exist_ok=True)
    booster.save_model(str(out))
    Path(str(out).replace(".txt", ".metrics.json")).write_text(json.dumps(metrics, indent=2))
    print(json.dumps(metrics, indent=2))


def synthetic(n: int = 600, seed: int = 0) -> pd.DataFrame:
    """Synthetic data for pipeline smoke tests only — never report these numbers."""
    rng = np.random.default_rng(seed)
    real = rng.random(n) < 0.6
    df = pd.DataFrame(
        {
            "mention_count": rng.poisson(np.where(real, 6, 2)) + 1,
            "distinct_authors": rng.poisson(np.where(real, 4, 1)) + 1,
            "source_diversity": rng.integers(1, 4, n),
            "geotag_count": rng.poisson(np.where(real, 2, 0.5)),
            "geotag_spread_m": np.where(real, rng.normal(600, 300, n), rng.normal(3000, 1500, n)).clip(0),
            "promo_score": np.where(real, rng.beta(1, 8, n), rng.beta(2, 3, n)),
            "has_route_hint": (rng.random(n) < np.where(real, 0.6, 0.2)).astype(float),
            "hidden_prob": rng.random(n),
            "days_since_last": rng.integers(1, 1000, n),
            "checkins": rng.poisson(np.where(real, 2, 0)),
            "is_real": real.astype(int),
        }
    )
    return df


if __name__ == "__main__":
    main()
