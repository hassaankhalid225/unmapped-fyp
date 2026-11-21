"""Shared LightGBM trainer for the tabular models (M3 credibility, M3b safety, M4, M5).

* Grouped K-fold CV (no trip/spot/region leakage) -> out-of-fold predictions and
  honest metrics, then a final model on all data with the mean best iteration.
* Categorical columns are integer-coded with a *fixed* vocabulary stored in the
  model meta JSON, so serving never depends on pandas category order.
* Every model is saved as `<name>.txt` (LightGBM) + `<name>.meta.json` (features,
  vocabularies, target transform, metrics, version). The API reads only these.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import lightgbm as lgb
import numpy as np
import pandas as pd
from sklearn.model_selection import GroupKFold, KFold, StratifiedGroupKFold


@dataclass
class TabularSpec:
    name: str
    features: list[str]
    target: str
    params: dict[str, Any]
    categorical: dict[str, list[str]] = field(default_factory=dict)  # column -> fixed vocabulary
    monotone: dict[str, int] = field(default_factory=dict)
    group: str | None = None
    target_transform: str = "none"  # none | log1p | log_ratio
    num_boost_round: int = 1000
    early_stopping_rounds: int = 50
    n_splits: int = 5
    stratify: bool = False


def encode(df: pd.DataFrame, spec: TabularSpec) -> pd.DataFrame:
    """Numeric matrix in `spec.features` order; unknown categories -> -1, missing -> NaN."""
    out = pd.DataFrame(index=df.index)
    for f in spec.features:
        if f in spec.categorical:
            vocab = {v: i for i, v in enumerate(spec.categorical[f])}
            out[f] = df[f].map(lambda v, vocab=vocab: vocab.get(str(v), -1)).astype(float)
        else:
            out[f] = pd.to_numeric(df[f], errors="coerce") if f in df else np.nan
    return out


def _params(spec: TabularSpec) -> dict[str, Any]:
    p = {"verbose": -1, **spec.params}
    if spec.monotone:
        p["monotone_constraints"] = [spec.monotone.get(f, 0) for f in spec.features]
    return p


def _dataset(x: pd.DataFrame, y, spec: TabularSpec) -> lgb.Dataset:
    cats = [f for f in spec.features if f in spec.categorical]
    return lgb.Dataset(x, y, categorical_feature=cats or "auto", free_raw_data=False)


def cross_validate(df: pd.DataFrame, spec: TabularSpec, seed: int = 42) -> tuple[np.ndarray, list[int]]:
    """Out-of-fold predictions (in model target space) and best iterations per fold."""
    x, y = encode(df, spec), df[spec.target].to_numpy()
    groups = df[spec.group].to_numpy() if spec.group else None
    n_splits = min(spec.n_splits, len(np.unique(groups)) if groups is not None else len(df))
    if spec.stratify and groups is not None:
        splitter = StratifiedGroupKFold(n_splits, shuffle=True, random_state=seed).split(x, y, groups)
    elif groups is not None:
        splitter = GroupKFold(n_splits).split(x, y, groups)
    else:
        splitter = KFold(n_splits, shuffle=True, random_state=seed).split(x)
    oof: np.ndarray | None = None
    iters = []
    for tr, va in splitter:
        b = lgb.train(
            _params(spec),
            _dataset(x.iloc[tr], y[tr], spec),
            num_boost_round=spec.num_boost_round,
            valid_sets=[_dataset(x.iloc[va], y[va], spec)],
            callbacks=[lgb.early_stopping(spec.early_stopping_rounds, verbose=False)],
        )
        pred = b.predict(x.iloc[va], num_iteration=b.best_iteration)
        if oof is None:  # (n,) for binary/regression, (n, k) for multiclass
            oof = np.full((len(df), *pred.shape[1:]), np.nan)
        oof[va] = pred
        iters.append(int(b.best_iteration or spec.num_boost_round))
    assert oof is not None
    return oof, iters


def fit_final(df: pd.DataFrame, spec: TabularSpec, n_rounds: int) -> lgb.Booster:
    return lgb.train(
        _params(spec),
        _dataset(encode(df, spec), df[spec.target].to_numpy(), spec),
        num_boost_round=max(1, n_rounds),
    )


def feature_importance(booster: lgb.Booster, spec: TabularSpec) -> dict[str, float]:
    gain = booster.feature_importance("gain")
    total = gain.sum() or 1.0
    return {
        f: float(g / total) for f, g in sorted(zip(spec.features, gain, strict=True), key=lambda t: -t[1])
    }


def save(
    booster: lgb.Booster, spec: TabularSpec, out_dir: Path, *, metrics: dict, extra: dict | None = None
) -> Path:
    out_dir.mkdir(parents=True, exist_ok=True)
    model_path = out_dir / f"{spec.name}.txt"
    booster.save_model(str(model_path))
    meta = {
        "name": spec.name,
        "version": f"{spec.name}-{datetime.now(UTC):%Y%m%dT%H%M%S}",
        "features": spec.features,
        "categorical": spec.categorical,
        "target": spec.target,
        "target_transform": spec.target_transform,
        "metrics": metrics,
        "feature_importance": feature_importance(booster, spec),
        **(extra or {}),
    }
    (out_dir / f"{spec.name}.meta.json").write_text(
        json.dumps(meta, indent=2, default=float), encoding="utf-8"
    )
    return model_path


def predict_rows(booster: lgb.Booster, meta: dict, rows: list[dict]) -> np.ndarray:
    """Serving-side helper (mirrors services/api app/ml/adapters.py)."""
    spec = TabularSpec(
        meta["name"], meta["features"], meta["target"], {}, categorical=meta.get("categorical", {})
    )
    return booster.predict(encode(pd.DataFrame(rows), spec))
