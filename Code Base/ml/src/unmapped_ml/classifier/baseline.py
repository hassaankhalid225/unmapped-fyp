"""M2 baseline: TF-IDF (char n-grams on the mention + word n-grams on the context)
+ scaled tabular features -> multinomial logistic regression. CPU, seconds to train.

Also the paper's ablation: `--text-only` drops the tabular block.

    unmapped-ml train-m2-baseline
"""

from __future__ import annotations

import argparse
import importlib
import json
from pathlib import Path

import joblib
import numpy as np
from scipy import sparse
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report, confusion_matrix, f1_score, roc_auc_score
from sklearn.preprocessing import StandardScaler

from unmapped_ml.classifier.features import CLASSES
from unmapped_ml.config import load_config
from unmapped_ml.data.io import read_jsonl as read_rows
from unmapped_ml.evaluation.metrics import bootstrap_ci
from unmapped_ml.paths import ROOT, artifact_path


class M2Baseline:
    def __init__(self, *, use_tabular: bool = True, C: float = 4.0, seed: int = 42) -> None:
        self.use_tabular = use_tabular
        self.mention_vec = TfidfVectorizer(
            analyzer="char_wb", ngram_range=(2, 5), min_df=1, sublinear_tf=True
        )
        self.context_vec = TfidfVectorizer(
            analyzer="word", ngram_range=(1, 2), min_df=2, sublinear_tf=True, max_features=50_000
        )
        self.scaler = StandardScaler()
        self.cls = LogisticRegression(C=C, max_iter=3000, class_weight="balanced", random_state=seed)
        self.worthy = LogisticRegression(C=C, max_iter=3000, class_weight="balanced", random_state=seed)

    def _x(self, rows: list[dict], fit: bool = False):
        mentions = [r["mention"].lower() for r in rows]
        contexts = [r["context"].lower() for r in rows]
        tab = np.asarray([r["tabular"] for r in rows], dtype=float)
        if fit:
            parts = [self.mention_vec.fit_transform(mentions), self.context_vec.fit_transform(contexts)]
            tab = self.scaler.fit_transform(tab)
        else:
            parts = [self.mention_vec.transform(mentions), self.context_vec.transform(contexts)]
            tab = self.scaler.transform(tab)
        if self.use_tabular:
            parts.append(sparse.csr_matrix(tab))
        return sparse.hstack(parts).tocsr()

    def fit(self, rows: list[dict]) -> M2Baseline:
        x = self._x(rows, fit=True)
        self.cls.fit(x, [r["label"] for r in rows])
        places = [i for i, r in enumerate(rows) if r["label"] != "not_a_place"]
        y_w = [rows[i]["worthy"] for i in places]
        if len(set(y_w)) > 1:
            self.worthy.fit(x[places], y_w)
        else:
            self.worthy = None  # type: ignore[assignment]
        return self

    def predict_proba(self, rows: list[dict]) -> tuple[np.ndarray, np.ndarray]:
        x = self._x(rows)
        p = self.cls.predict_proba(x)
        order = [list(self.cls.classes_).index(c) if c in self.cls.classes_ else None for c in CLASSES]
        probs = np.stack([p[:, i] if i is not None else np.zeros(len(rows)) for i in order], axis=1)
        worthy = self.worthy.predict_proba(x)[:, 1] if self.worthy is not None else np.full(len(rows), 0.5)
        return probs, worthy


def evaluate(rows: list[dict], probs: np.ndarray, worthy: np.ndarray) -> dict:
    y = np.asarray([CLASSES.index(r["label"]) for r in rows])
    pred = probs.argmax(1)
    out = {
        "macro_f1": float(
            f1_score(y, pred, average="macro", labels=list(range(len(CLASSES))), zero_division=0)
        ),
        "report": classification_report(
            y,
            pred,
            labels=list(range(len(CLASSES))),
            target_names=list(CLASSES),
            output_dict=True,
            zero_division=0,
        ),
        "confusion": confusion_matrix(y, pred, labels=list(range(len(CLASSES)))).tolist(),
        "macro_f1_95ci": bootstrap_ci(
            lambda ix: f1_score(
                y[ix], pred[ix], average="macro", labels=list(range(len(CLASSES))), zero_division=0
            ),
            len(y),
            n_boot=300,
        ),
    }
    places = np.asarray([r["label"] != "not_a_place" for r in rows])
    yw = np.asarray([r["worthy"] for r in rows])
    if places.any() and len(set(yw[places])) > 1:
        out["worthy_auc"] = float(roc_auc_score(yw[places], worthy[places]))
    for field in ("script", "label_source"):
        groups: dict[str, list[int]] = {}
        for i, r in enumerate(rows):
            groups.setdefault(str(r.get(field)), []).append(i)
        out[f"macro_f1_by_{field}"] = {
            g: float(
                f1_score(y[ix], pred[ix], average="macro", labels=list(range(len(CLASSES))), zero_division=0)
            )
            for g, ix in groups.items()
        }
    held = [i for i, r in enumerate(rows) if r.get("entity_holdout")]
    if held:
        out["macro_f1_unseen_entities"] = float(
            f1_score(y[held], pred[held], average="macro", labels=list(range(len(CLASSES))), zero_division=0)
        )
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="m2_classifier")
    ap.add_argument("--exclude-sources", nargs="*", default=[])
    a = ap.parse_args()
    cfg = load_config(a.config)
    data = {k: read_rows(ROOT / v) for k, v in cfg["data"].items()}
    train = [r for r in data["train"] if r["label_source"] not in set(a.exclude_sources)]
    out_dir = artifact_path(cfg["output_dir"])
    out_dir.mkdir(parents=True, exist_ok=True)
    results = {}
    for name, use_tab in (("text_only", False), ("text_plus_tabular", True)):
        # instantiate via the module so pickles reference unmapped_ml.classifier.baseline, not __main__
        module = importlib.import_module("unmapped_ml.classifier.baseline")

        m = module.M2Baseline(use_tabular=use_tab, seed=cfg["train"]["seed"]).fit(train)
        results[name] = evaluate(data["test"], *m.predict_proba(data["test"]))
        if use_tab:
            joblib.dump(m, out_dir / "baseline.joblib")
    (out_dir / "baseline_report.json").write_text(
        json.dumps(results, indent=2, default=float), encoding="utf-8"
    )
    print(json.dumps({k: v["macro_f1"] for k, v in results.items()}, indent=2))
    from unmapped_ml.registry import evaluated_without_gold, register

    register(
        "m2_baseline",
        Path(out_dir / "baseline.joblib"),
        metrics={"test_macro_f1": results["text_plus_tabular"]["macro_f1"]},
        extra={"synthetic": evaluated_without_gold(data["test"])},
    )


if __name__ == "__main__":
    main()
