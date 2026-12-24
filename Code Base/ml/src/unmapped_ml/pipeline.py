"""Hidden-spot discovery batch: posts.jsonl -> candidates.jsonl (-> services/api scripts/import_candidates.py).

    unmapped-ml discover --posts data/raw/posts.jsonl --gazetteer data/gazetteer_seed.csv \\
        --out data/processed/candidates.jsonl

Stages (Documentation/06): dedupe -> M1 spans -> M2 hidden/known/not_a_place ->
geocode (gazetteer / geotags / anchor+route hint) -> cluster across posts -> M3
credibility. Every stage uses the trained artifact when present (artifacts/registry.json)
and a deterministic fallback otherwise. Output never publishes anything: candidates go
to the human verification queue (AGENTS.md §2.1, §2.5).
"""

from __future__ import annotations

import argparse
from collections import defaultdict
from pathlib import Path

from unmapped_ml import __version__
from unmapped_ml.classifier.features import build_rows
from unmapped_ml.classifier.infer import HiddenSpotScorer
from unmapped_ml.credibility.features import candidate_features
from unmapped_ml.credibility.infer import CredibilityScorer, default_model_path
from unmapped_ml.data.io import read_posts, write_jsonl
from unmapped_ml.data.schemas import Candidate, Post
from unmapped_ml.geocode import route_hints
from unmapped_ml.geocode.cluster import merge
from unmapped_ml.geocode.gazetteer import Gazetteer
from unmapped_ml.geocode.resolver import resolve
from unmapped_ml.ner.infer import SpotExtractor, default_onnx_dir
from unmapped_ml.text.normalize import dedupe

HIDDEN_MIN_PROB = 0.4  # M2 hidden probability needed to keep a mention as a candidate


def registered_version(model_id: str, default: str) -> str:
    """Which training run produced the model, so every candidate is traceable."""
    from unmapped_ml.registry import load_registry

    return load_registry().get(model_id, {}).get("version", default)


def default_m2() -> HiddenSpotScorer:
    from unmapped_ml.paths import ARTIFACTS
    from unmapped_ml.registry import load_registry

    reg = load_registry()
    onnx = ARTIFACTS / reg["m2_classifier"]["path"] / "onnx" if "m2_classifier" in reg else None
    base = ARTIFACTS / reg["m2_baseline"]["path"] if "m2_baseline" in reg else None
    if onnx and onnx.exists():
        return HiddenSpotScorer(onnx, base, registered_version("m2_classifier", "m2"))
    return HiddenSpotScorer(None, base, registered_version("m2_baseline", "m2"))


def discover(
    posts: list[Post],
    gaz: Gazetteer,
    *,
    extractor: SpotExtractor | None = None,
    m2: HiddenSpotScorer | None = None,
    m3: CredibilityScorer | None = None,
) -> list[dict]:
    extractor = extractor or SpotExtractor(gaz, default_onnx_dir(), registered_version("m1_ner", "m1"))
    m2 = m2 or default_m2()
    m3 = m3 or CredibilityScorer(default_model_path())
    keep = dedupe([p.text for p in posts])
    posts = [posts[i] for i in keep]

    annotated = []
    for post in posts:
        spans = extractor(post.text).spans
        annotated.append(
            {
                "id": post.id, "text": post.text, "author_hash": post.author_hash, "geotag": post.geotag,
                "spans": [list(s) for s in spans],
                "mentions": [{"start": s, "end": e, "text": post.text[s:e]} for s, e, lab in spans if lab == "PLACE"],
            }
        )  # fmt: skip
    m2_rows = build_rows(annotated, gaz)
    preds = {r["id"]: p for r, p in zip(m2_rows, m2.predict(m2_rows), strict=True)}

    raw: list[Candidate] = []
    last_date: dict[str, str] = defaultdict(str)
    for post, ann in zip(posts, annotated, strict=True):
        anchors = [post.text[s:e] for s, e, lab in ann["spans"] if lab == "ANCHOR"]
        hint = route_hints.parse(post.text)
        for i, m in enumerate(ann["mentions"]):
            pred = preds[f"{post.id}#{i}"]
            if pred.label != "hidden" or pred.probs["hidden"] < HIDDEN_MIN_PROB:
                continue  # known places and non-places are not hidden-spot candidates
            res = resolve(
                m["text"], gaz, anchors=anchors, geotags=[post.geotag] if post.geotag else None, hint=hint
            )
            if res.method == "gazetteer":
                continue
            raw.append(
                Candidate(
                    name=m["text"].title() if m["text"].isascii() else m["text"],
                    lat=res.lat, lng=res.lng, uncertainty_m=res.uncertainty_m, post_ids=[post.id],
                    authors={post.author_hash}, sources={post.source}, geotags=[post.geotag] if post.geotag else [],
                    snippets=[post.text[:280]], hidden_prob=pred.probs["hidden"], route_hints=hint.raw,
                )
            )  # fmt: skip
            key = m["text"].lower()
            last_date[key] = max(last_date[key], post.date or "")

    out = []
    for c in merge(raw):
        f = candidate_features(c, last_date=last_date.get(c.name.lower()) or None)
        c.credibility, contrib = m3.score(f)
        out.append(
            {
                "name": c.name,
                "lat": c.lat,
                "lng": c.lng,
                "uncertainty_m": c.uncertainty_m,
                "mention_count": len(c.post_ids),
                "distinct_authors": len(c.authors),
                "credibility": round(c.credibility, 3),
                "ml_scores": {
                    "hidden_prob": round(c.hidden_prob, 4),
                    "features": f,
                    "credibility_contributions": contrib,
                    "models": {"m1": extractor.version, "m2": m2.version, "m3": m3.version},
                },
                "evidence": [
                    {"post_id": pid, "snippet": s} for pid, s in zip(c.post_ids, c.snippets, strict=False)
                ],
                "model_version": f"unmapped-ml-{__version__}|{extractor.version}|{m2.version}|{m3.version}",
            }
        )
    return sorted(out, key=lambda r: -r["credibility"])


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--posts", required=True)
    ap.add_argument("--gazetteer", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    rows = discover(list(read_posts(a.posts)), Gazetteer.from_csv(Path(a.gazetteer)))
    print(f"wrote {write_jsonl(rows, a.out)} candidates -> {a.out}")


if __name__ == "__main__":
    main()
