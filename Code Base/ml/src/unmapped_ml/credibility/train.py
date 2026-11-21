"""Train M3 credibility (LightGBM, monotone constraints, isotonic calibration).

    unmapped-ml train-credibility                       # data from configs/m3_credibility.yaml
    unmapped-ml train-credibility --synthetic 3000      # pipeline smoke test (never report)

Label: `is_real` = field/guide/admin verified that the spot exists (D3, Documentation/06 §2).
Outputs artifacts/m3/: m3_credibility.txt + .meta.json (incl. calibration curve) + report.
"""

from __future__ import annotations

import argparse
import json

import lightgbm as lgb
import numpy as np
import pandas as pd
from sklearn.isotonic import IsotonicRegression
from sklearn.metrics import average_precision_score, roc_auc_score

from unmapped_ml.config import load_config
from unmapped_ml.credibility.features import FEATURES
from unmapped_ml.evaluation.metrics import bootstrap_ci, expected_calibration_error, precision_at_k
from unmapped_ml.paths import ROOT, artifact_path
from unmapped_ml.tabular.lgbm import TabularSpec, cross_validate, fit_final, save


def spec_from(cfg: dict) -> TabularSpec:
    return TabularSpec(
        name="m3_credibility",
        features=list(FEATURES),
        target=cfg["target"],
        params=cfg["params"],
        monotone=cfg.get("monotone", {}),
        group=cfg.get("group"),
        num_boost_round=cfg["num_boost_round"],
        early_stopping_rounds=cfg["early_stopping_rounds"],
        n_splits=cfg.get("cv_folds", 5),
        stratify=True,
    )


def train(df: pd.DataFrame, cfg: dict) -> tuple[lgb.Booster, dict]:
    spec = spec_from(cfg)
    if spec.group and spec.group not in df:
        spec.group = None
    if spec.group is None:
        df = df.assign(_g=np.arange(len(df)))
        spec.group = "_g"
    oof, iters = cross_validate(df, spec, seed=cfg["params"].get("seed", 42))
    y = df[spec.target].astype(int).to_numpy()
    iso = IsotonicRegression(out_of_bounds="clip", y_min=0, y_max=1).fit(oof, y)
    cal = iso.predict(oof)
    k = max(1, int(0.1 * len(y)))
    metrics = {
        "auc": float(roc_auc_score(y, oof)),
        "auc_95ci": bootstrap_ci(
            lambda ix: roc_auc_score(y[ix], oof[ix]) if len(set(y[ix])) > 1 else 0.5, len(y), n_boot=300
        ),
        "pr_auc": float(average_precision_score(y, oof)),
        "ece_raw": expected_calibration_error(y, oof),
        "ece_calibrated_in_sample": expected_calibration_error(y, cal),
        f"precision_at_{k}": precision_at_k(y, cal, k),
        "n": len(y),
        "positive_rate": float(y.mean()),
        "cv_best_iterations": iters,
    }
    booster = fit_final(df, spec, int(np.mean(iters)))
    booster.calibration = {  # type: ignore[attr-defined]
        "x": iso.X_thresholds_.tolist(),
        "y": iso.y_thresholds_.tolist(),
    }
    return booster, metrics


def explain(booster: lgb.Booster, row: dict[str, float]) -> dict[str, float]:
    """Per-feature SHAP contributions (LightGBM native TreeSHAP) shown to moderators."""
    x = pd.DataFrame([row])[list(FEATURES)]
    contrib = booster.predict(x, pred_contrib=True)[0]
    return {f: float(c) for f, c in zip([*FEATURES, "bias"], contrib, strict=True)}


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


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="m3_credibility")
    ap.add_argument("--synthetic", type=int, help="train on N synthetic rows (smoke test)")
    a = ap.parse_args()
    cfg = load_config(a.config)
    df = synthetic(a.synthetic) if a.synthetic else pd.read_csv(ROOT / cfg["data"])
    booster, metrics = train(df, cfg)
    out_dir = artifact_path(cfg["output_dir"])
    save(booster, spec_from(cfg), out_dir, metrics=metrics,
         extra={"calibration": booster.calibration, "synthetic": bool(a.synthetic)})  # type: ignore[attr-defined]  # fmt: skip
    from unmapped_ml.registry import register

    register(
        "m3_credibility",
        out_dir / "m3_credibility.txt",
        metrics={"auc": metrics["auc"]},
        extra={"synthetic": bool(a.synthetic)},
    )
    print(json.dumps(metrics, indent=2, default=float))


if __name__ == "__main__":
    main()
