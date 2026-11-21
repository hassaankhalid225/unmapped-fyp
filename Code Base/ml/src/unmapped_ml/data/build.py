"""Build every training set from one pool of annotated posts.

    unmapped-ml build-datasets --synthetic 6000                       # day-one / smoke
    unmapped-ml build-datasets --gold data/processed/gold.jsonl \\
        --raw-posts data/raw/posts.jsonl --synthetic 3000              # real study

Sources and where they may go (prevents optimistic evaluation):

| label_source | train | dev | test |
|---|---|---|---|
| gold (Label Studio, adjudicated) | yes | yes | yes (frozen) |
| weak (labelling functions on raw posts) | yes | no | no |
| synthetic (generator) | yes | only if no gold | only if no gold |

Outputs in data/processed/: ner_{train,dev,test}.jsonl, m2_{train,dev,test}.jsonl,
split_manifest.json (frozen), dataset_stats.json.
"""

from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path

from unmapped_ml.classifier.features import build_rows
from unmapped_ml.data.io import write_jsonl
from unmapped_ml.data.scripts import detect_script
from unmapped_ml.data.splits import SPLITS, assign_splits
from unmapped_ml.data.synthetic import Generator, gazetteer_rows
from unmapped_ml.geocode.gazetteer import GazEntry, Gazetteer
from unmapped_ml.ner.bio import example_from_spans
from unmapped_ml.ner.weak_labeler import weak_spans
from unmapped_ml.paths import DATA, PROCESSED
from unmapped_ml.text.normalize import dedupe, normalize


def read_jsonl(path: str | Path) -> list[dict]:
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def weak_annotate(posts: list[dict], gaz: Gazetteer) -> list[dict]:
    out = []
    for p in posts:
        spans = [list(s) for s in weak_spans(p["text"], gaz)]
        out.append(
            {
                **p,
                "script": p.get("lang_hint") or detect_script(p["text"]),
                "region": p.get("region", "unknown"),
                "label_source": "weak",
                "spans": spans,
                # weak M2 label: gazetteer-known -> known, otherwise hidden (noisy by design)
                "mentions": [
                    {
                        "start": s,
                        "end": e,
                        "text": p["text"][s:e],
                        "cls": "known" if gaz.match(p["text"][s:e], min_score=90) else "hidden",
                        "worthy": True,
                        "entity_id": None,
                    }
                    for s, e, lab in spans
                    if lab == "PLACE"
                ],
            }
        )
    return out


def merged_gazetteer(path: str | None, synthetic: bool) -> Gazetteer:
    entries: list[GazEntry] = []
    if path:
        entries += Gazetteer.from_csv(path).entries
    if synthetic:
        entries += [
            GazEntry(r["name"], r["lat"], r["lng"], r["kind"], (r["aliases"],) if r["aliases"] else ())
            for r in gazetteer_rows()
        ]
    return Gazetteer(entries)


def build(
    *,
    gold: list[dict],
    weak: list[dict],
    synthetic: list[dict],
    gaz: Gazetteer,
    out_dir: Path,
    seed: int = 42,
) -> dict:
    out_dir.mkdir(parents=True, exist_ok=True)
    has_gold = bool(gold)
    # held-out pool decides dev/test: gold when we have it, otherwise synthetic
    evaluable = gold if has_gold else synthetic
    split_of = assign_splits(evaluable, seed=seed, manifest=out_dir / "split_manifest.json")
    for p in evaluable:
        p["split"] = split_of[p["id"]]
    if not has_gold:
        # synthetic entity-holdout rows are only for testing generalisation to unseen names
        for p in synthetic:
            if p.get("entity_holdout"):
                p["split"] = "test"
    for p in weak + (synthetic if has_gold else []):
        p["split"] = "train"
    pool = [*evaluable, *weak, *(synthetic if has_gold else [])]
    # drop reposts of held-out posts from train/dev (cross-source leakage). Synthetic rows
    # share templates by design, so only real (gold/weak) text is compared.
    held = {normalize(p["text"]) for p in pool if p["split"] != "train" and p["label_source"] != "synthetic"}
    pool = [
        p
        for p in pool
        if p["split"] != "train" or p["label_source"] == "synthetic" or normalize(p["text"]) not in held
    ]
    real_train = [p for p in pool if p["split"] == "train" and p["label_source"] != "synthetic"]
    if len(real_train) <= 20_000:  # O(n^2) near-duplicate removal inside real training data
        keep = {id(real_train[i]) for i in dedupe([p["text"] for p in real_train])}
        pool = [p for p in pool if p["split"] != "train" or p["label_source"] == "synthetic" or id(p) in keep]

    stats: dict = {"has_gold": has_gold, "ner": {}, "m2": {}}
    m2_rows = build_rows(pool, gaz)
    for split in SPLITS:
        posts = [p for p in pool if p["split"] == split]
        ner = [
            example_from_spans(
                p["text"],
                [tuple(s) for s in p["spans"]],
                id=p["id"],
                author_hash=p.get("author_hash", ""),
                script=p.get("script", "unknown"),
                region=p.get("region", "unknown"),
                label_source=p.get("label_source", "unknown"),
                entity_holdout=bool(p.get("entity_holdout", False)),
            )
            for p in posts
        ]
        write_jsonl(ner, out_dir / f"ner_{split}.jsonl")
        m2 = [r for r in m2_rows if r["split"] == split]
        write_jsonl(m2, out_dir / f"m2_{split}.jsonl")
        stats["ner"][split] = {
            "n": len(ner),
            "by_source": dict(Counter(r["label_source"] for r in ner)),
            "by_script": dict(Counter(r["script"] for r in ner)),
            "entities": dict(Counter(t[2:] for r in ner for t in r["tags"] if t.startswith("B-"))),
        }
        stats["m2"][split] = {"n": len(m2), "by_label": dict(Counter(r["label"] for r in m2))}
    (out_dir / "dataset_stats.json").write_text(json.dumps(stats, indent=2), encoding="utf-8")
    return stats


def main() -> None:
    ap = argparse.ArgumentParser(description="Build NER + M2 datasets")
    ap.add_argument("--gold", nargs="*", default=[], help="annotated jsonl (from labelstudio export)")
    ap.add_argument("--raw-posts", nargs="*", default=[], help="raw posts jsonl to weak-label")
    ap.add_argument("--synthetic", type=int, default=0, help="number of synthetic posts")
    ap.add_argument("--gazetteer", default=str(DATA / "gazetteer_seed.csv"))
    ap.add_argument("--out-dir", default=str(PROCESSED))
    ap.add_argument("--seed", type=int, default=42)
    a = ap.parse_args()
    gaz = merged_gazetteer(a.gazetteer, synthetic=a.synthetic > 0)
    gold = [p for f in a.gold for p in read_jsonl(f)]
    raw = [p for f in a.raw_posts for p in read_jsonl(f)]
    synthetic = Generator(a.seed).corpus(a.synthetic) if a.synthetic else []
    if not (gold or raw or synthetic):
        ap.error("give at least one of --gold, --raw-posts, --synthetic")
    stats = build(
        gold=gold, weak=weak_annotate(raw, gaz), synthetic=synthetic, gaz=gaz, out_dir=Path(a.out_dir)
    )
    print(json.dumps(stats, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
