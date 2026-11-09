"""Hidden-spot discovery batch: posts.jsonl → candidates.jsonl (for services/api scripts/import_candidates.py).

python -m unmapped_ml.pipeline --posts data/samples/posts_sample.jsonl --gazetteer data/gazetteer.csv --out data/processed/candidates.jsonl
"""

from __future__ import annotations

import argparse
from collections import defaultdict

from unmapped_ml import __version__
from unmapped_ml.credibility.features import candidate_features, rule_score
from unmapped_ml.data.io import read_posts, write_jsonl
from unmapped_ml.data.schemas import Candidate, Post
from unmapped_ml.geocode import route_hints
from unmapped_ml.geocode.cluster import merge
from unmapped_ml.geocode.gazetteer import Gazetteer
from unmapped_ml.geocode.resolver import resolve
from unmapped_ml.ner import rule_extractor
from unmapped_ml.text.normalize import dedupe


def discover(posts: list[Post], gaz: Gazetteer) -> list[dict]:
    keep = dedupe([p.text for p in posts])
    posts = [posts[i] for i in keep]
    raw: list[Candidate] = []
    last_date: dict[str, str] = defaultdict(str)
    for post in posts:
        mentions = rule_extractor.extract(post, gaz)  # swap for ner.infer when M1 is trained
        anchors = [m.text for m in mentions if m.label == "ANCHOR"]
        hint = route_hints.parse(post.text)
        for m in (m for m in mentions if m.label == "PLACE"):
            if gaz.match(m.text) is not None:
                continue  # known place → not a hidden-spot candidate
            res = resolve(
                m.text, gaz, anchors=anchors, geotags=[post.geotag] if post.geotag else None, hint=hint
            )
            raw.append(
                Candidate(
                    name=m.text.title(),
                    lat=res.lat,
                    lng=res.lng,
                    uncertainty_m=res.uncertainty_m,
                    post_ids=[post.id],
                    authors={post.author_hash},
                    sources={post.source},
                    geotags=[post.geotag] if post.geotag else [],
                    snippets=[post.text[:280]],
                    hidden_prob=0.8,
                    route_hints=hint.raw,
                )
            )
            last_date[m.text.lower()] = max(last_date[m.text.lower()], post.date or "")
    out = []
    for c in merge(raw):
        f = candidate_features(c, last_date=last_date.get(c.name.lower()) or None)
        c.credibility = rule_score(f)
        out.append(
            {
                "name": c.name,
                "lat": c.lat,
                "lng": c.lng,
                "uncertainty_m": c.uncertainty_m,
                "mention_count": len(c.post_ids),
                "distinct_authors": len(c.authors),
                "credibility": round(c.credibility, 3),
                "ml_scores": {"hidden_prob": c.hidden_prob, "features": f, "credibility_model": "rule_v1"},
                "evidence": [
                    {"post_id": pid, "snippet": s} for pid, s in zip(c.post_ids, c.snippets, strict=False)
                ],
                "model_version": f"unmapped-ml-{__version__}",
            }
        )
    return sorted(out, key=lambda r: -r["credibility"])


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--posts", required=True)
    ap.add_argument("--gazetteer", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    n = write_jsonl(discover(list(read_posts(a.posts)), Gazetteer.from_csv(a.gazetteer)), a.out)
    print(f"wrote {n} candidates → {a.out}")


if __name__ == "__main__":
    main()
