"""Entity-level evaluation for M1 (seqeval, strict IOB2) with the paper's breakdowns.

python -m unmapped_ml.ner.evaluate --baseline rules --test data/processed/ner_test.jsonl
"""

from __future__ import annotations

import argparse
import json
from collections import defaultdict
from collections.abc import Sequence

import numpy as np

from unmapped_ml.evaluation.metrics import bootstrap_ci
from unmapped_ml.ner.bio import repair


def _prf(gold: Sequence[Sequence[str]], pred: Sequence[Sequence[str]]) -> dict[str, float]:
    from seqeval.metrics import f1_score, precision_score, recall_score
    from seqeval.scheme import IOB2

    kw = {"mode": "strict", "scheme": IOB2, "zero_division": 0}
    return {
        "precision": float(precision_score(gold, pred, **kw)),
        "recall": float(recall_score(gold, pred, **kw)),
        "f1": float(f1_score(gold, pred, **kw)),
        "n": len(gold),
    }


def report(rows: Sequence[dict], preds: Sequence[Sequence[str]], *, ci: bool = True) -> dict:
    """rows: NER rows (tokens, tags, script, label_source, entity_holdout); preds aligned."""
    from seqeval.metrics import classification_report
    from seqeval.scheme import IOB2

    gold = [list(r["tags"]) for r in rows]
    pred = [repair(list(p) + ["O"] * (len(g) - len(p)))[: len(g)] for p, g in zip(preds, gold, strict=True)]
    out: dict = {"overall": _prf(gold, pred)}
    per_type = classification_report(
        gold, pred, mode="strict", scheme=IOB2, output_dict=True, zero_division=0
    )
    out["per_type"] = {
        k: {m: float(v) for m, v in d.items()}
        for k, d in per_type.items()
        if k not in ("micro avg", "weighted avg")
    }
    for field in ("script", "label_source", "region"):
        groups: dict[str, list[int]] = defaultdict(list)
        for i, r in enumerate(rows):
            groups[str(r.get(field, "unknown"))].append(i)
        out[f"by_{field}"] = {
            g: _prf([gold[i] for i in ix], [pred[i] for i in ix]) for g, ix in groups.items()
        }
    held = [i for i, r in enumerate(rows) if r.get("entity_holdout")]
    if held:
        out["unseen_entities"] = _prf([gold[i] for i in held], [pred[i] for i in held])
    if ci and len(rows) > 1:
        from seqeval.metrics import f1_score

        out["overall"]["f1_95ci"] = bootstrap_ci(
            lambda ix: f1_score([gold[i] for i in ix], [pred[i] for i in ix], mode="strict", scheme=IOB2),
            len(rows),
            n_boot=300,
        )
    return out


def rule_baseline(rows: Sequence[dict], gazetteer_csv: str) -> list[list[str]]:
    """Labelling-function baseline on the same words (paper baseline)."""
    from unmapped_ml.geocode.gazetteer import Gazetteer
    from unmapped_ml.ner.bio import spans_to_tags
    from unmapped_ml.ner.weak_labeler import weak_spans
    from unmapped_ml.text.tokenize import tokenize

    gaz = Gazetteer.from_csv(gazetteer_csv)
    out = []
    for r in rows:
        text = r.get("text") or " ".join(r["tokens"])
        toks = tokenize(text)
        tags = spans_to_tags(toks, weak_spans(text, gaz))
        out.append(tags if len(tags) == len(r["tags"]) else ["O"] * len(r["tags"]))
    return out


def main() -> None:
    from unmapped_ml.ner.data import read_rows
    from unmapped_ml.paths import DATA

    ap = argparse.ArgumentParser()
    ap.add_argument("--test", required=True)
    ap.add_argument("--baseline", choices=["rules"], default="rules")
    ap.add_argument("--gazetteer", default=str(DATA / "gazetteer_seed.csv"))
    a = ap.parse_args()
    rows = read_rows(a.test)
    print(json.dumps(report(rows, rule_baseline(rows, a.gazetteer)), indent=2, default=float))


if __name__ == "__main__":
    np.seterr(all="ignore")
    main()
