"""M2 serving with graceful fallbacks: ONNX model -> TF-IDF baseline -> lexical heuristic."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from unmapped_ml.classifier.features import CLASSES, TABULAR
from unmapped_ml.classifier.hidden_spot_classifier import HiddenSpotClassifier


@dataclass(slots=True)
class M2Prediction:
    label: str
    probs: dict[str, float]
    worthy_prob: float
    model_version: str


class HiddenSpotScorer:
    def __init__(
        self, onnx_dir: Path | None = None, baseline_path: Path | None = None, version: str = "m2"
    ) -> None:
        self.kind = "heuristic"
        self.version = "heuristic_v1"
        if onnx_dir is not None and (Path(onnx_dir) / "m2_config.json").exists():
            import onnxruntime as ort
            from tokenizers import Tokenizer

            d = Path(onnx_dir)
            f = d / "model.int8.onnx" if (d / "model.int8.onnx").exists() else d / "model.onnx"
            self.session = ort.InferenceSession(str(f), providers=["CPUExecutionProvider"])
            self.meta = json.loads((d / "m2_config.json").read_text(encoding="utf-8"))
            self.tok = Tokenizer.from_file(str(d / "tokenizer.json"))
            self.tok.enable_truncation(max_length=self.meta["max_length"])
            self.kind, self.version = "onnx", version
        elif baseline_path is not None and Path(baseline_path).exists():
            import joblib

            self.baseline = joblib.load(baseline_path)
            self.kind, self.version = "baseline", f"{version}_tfidf"
        else:
            self.heuristic = HiddenSpotClassifier()

    def predict(self, rows: list[dict]) -> list[M2Prediction]:
        """rows: dicts from classifier.features.build_rows (mention, context, tabular)."""
        if not rows:
            return []
        if self.kind == "onnx":
            probs, worthy = self._onnx(rows)
        elif self.kind == "baseline":
            probs, worthy = self.baseline.predict_proba(rows)
        else:
            probs, worthy = self._heuristic(rows)
        return [
            M2Prediction(
                CLASSES[int(p.argmax())],
                {c: float(v) for c, v in zip(CLASSES, p, strict=True)},
                float(w),
                self.version,
            )
            for p, w in zip(probs, worthy, strict=True)
        ]

    def _onnx(self, rows):
        mean, std = np.asarray(self.meta["tab_mean"]), np.asarray(self.meta["tab_std"])
        probs, worthy = [], []
        for r in rows:  # batch of 1 avoids padding logic; pipeline volumes are small
            enc = self.tok.encode(r["mention"], r["context"])
            ids = np.asarray([enc.ids], dtype=np.int64)
            tab = ((np.asarray([r["tabular"]], dtype=np.float32) - mean) / std).astype(np.float32)
            logits, w = self.session.run(
                None, {"input_ids": ids, "attention_mask": np.ones_like(ids), "tabular": tab}
            )
            e = np.exp(logits[0] - logits[0].max())
            probs.append(e / e.sum())
            worthy.append(1 / (1 + np.exp(-w[0])))
        return np.asarray(probs), np.asarray(worthy)

    def _heuristic(self, rows):
        probs, worthy = [], []
        osm = TABULAR.index("osm_match_score")
        for r in rows:
            h = self.heuristic.predict(r["mention"], r["context"]).hidden_probability
            known = min(1.0, r["tabular"][osm]) * (1 - h)
            p = np.asarray([h, known, 0.0]) + 1e-3
            probs.append(p / p.sum())
            worthy.append(0.7)
        return np.asarray(probs), np.asarray(worthy)
