"""M3 serving: calibrated LightGBM credibility + SHAP explanation; rule fallback."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from unmapped_ml.credibility.features import FEATURES, rule_score


class CredibilityScorer:
    def __init__(self, model_path: Path | None = None) -> None:
        self.booster = None
        self.version = "rule_v1"
        if model_path is not None and Path(model_path).exists():
            import lightgbm as lgb

            self.booster = lgb.Booster(model_file=str(model_path))
            meta_path = Path(str(model_path).replace(".txt", ".meta.json"))
            self.meta = json.loads(meta_path.read_text(encoding="utf-8")) if meta_path.exists() else {}
            self.version = self.meta.get("version", "m3")

    def _calibrate(self, p: np.ndarray) -> np.ndarray:
        cal = self.meta.get("calibration") if self.booster is not None else None
        return np.interp(p, cal["x"], cal["y"]) if cal and cal.get("x") else p

    def score(self, feats: dict[str, float]) -> tuple[float, dict[str, float]]:
        """-> (credibility in [0,1], per-feature contribution for moderators)."""
        if self.booster is None:
            return rule_score(feats), {}
        x = np.asarray([[feats[f] for f in FEATURES]], dtype=float)
        p = float(self._calibrate(self.booster.predict(x))[0])
        contrib = self.booster.predict(x, pred_contrib=True)[0]
        return p, {f: round(float(c), 4) for f, c in zip(FEATURES, contrib, strict=False)}


def default_model_path() -> Path | None:
    from unmapped_ml.paths import ARTIFACTS
    from unmapped_ml.registry import load_registry

    entry = load_registry().get("m3_credibility")
    p = ARTIFACTS / entry["path"] if entry else ARTIFACTS / "tabular" / "m3_credibility.txt"
    return p if p.exists() else None
