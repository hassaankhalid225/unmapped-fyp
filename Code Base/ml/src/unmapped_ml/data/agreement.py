"""Inter-annotator agreement (Research/05 §5): token-level Cohen's kappa + span-level F1.

    python -m unmapped_ml.data.agreement --ls-json export.json
Reports per pair of annotators on the overlapping tasks. Target kappa >= 0.7.
"""

from __future__ import annotations

import argparse
import itertools
import json
from collections import defaultdict
from pathlib import Path

from sklearn.metrics import cohen_kappa_score

from unmapped_ml.ner.bio import spans_to_tags
from unmapped_ml.text.tokenize import tokenize


def _entity_tags(post: dict) -> list[str]:
    tags = spans_to_tags(tokenize(post["text"]), [tuple(s) for s in post["spans"]])
    return [t[2:] if t != "O" else "O" for t in tags]  # B/I collapsed: agreement on entity type


def agreement(posts: list[dict]) -> dict:
    by_task: dict[str, dict[str, dict]] = defaultdict(dict)
    for p in posts:
        by_task[p["id"]][p["annotator"]] = p
    pairs: dict[tuple[str, str], dict[str, list]] = defaultdict(
        lambda: {"a": [], "b": [], "sa": [], "sb": []}
    )
    for anns in by_task.values():
        for x, y in itertools.combinations(sorted(anns), 2):
            d = pairs[(x, y)]
            d["a"] += _entity_tags(anns[x])
            d["b"] += _entity_tags(anns[y])
            d["sa"].append({tuple(s) for s in anns[x]["spans"]})
            d["sb"].append({tuple(s) for s in anns[y]["spans"]})
    out = {}
    for (x, y), d in pairs.items():
        tp = sum(len(a & b) for a, b in zip(d["sa"], d["sb"], strict=True))
        na, nb = sum(map(len, d["sa"])), sum(map(len, d["sb"]))
        f1 = 2 * tp / (na + nb) if na + nb else 1.0
        out[f"{x}~{y}"] = {
            "tasks": len(d["sa"]),
            "token_kappa": round(float(cohen_kappa_score(d["a"], d["b"])), 4) if d["a"] else None,
            "span_f1_exact": round(f1, 4),
        }
    return out


def main() -> None:
    from unmapped_ml.data.labelstudio import export_to_annotated

    ap = argparse.ArgumentParser()
    ap.add_argument("--ls-json", required=True)
    a = ap.parse_args()
    tasks = json.loads(Path(a.ls_json).read_text(encoding="utf-8"))
    print(json.dumps(agreement(export_to_annotated(tasks, all_annotators=True)), indent=2))


if __name__ == "__main__":
    main()
