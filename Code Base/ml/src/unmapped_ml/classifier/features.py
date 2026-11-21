"""M2 inputs: text pair (mention, context) + tabular evidence features.

The same function builds training rows and inference rows, so features can never
drift between training and serving. Column order of `TABULAR` is the model
contract (append only; it is saved next to every trained model).
"""

from __future__ import annotations

import math
from collections import defaultdict
from collections.abc import Sequence

from unmapped_ml.classifier.hidden_spot_classifier import COMMERCIAL_CUES, EXCLUSIVITY_CUES
from unmapped_ml.geocode.cross_script import CrossScriptLinker, consonant_skeleton
from unmapped_ml.geocode.gazetteer import Gazetteer
from unmapped_ml.geocode.geo import haversine_m
from unmapped_ml.text.normalize import normalize, promo_score
from unmapped_ml.text.tokenize import tokenize

CLASSES: tuple[str, ...] = ("hidden", "known", "not_a_place")
TABULAR: tuple[str, ...] = (
    "osm_match_score",
    "google_match",
    "mention_count",
    "distinct_authors",
    "has_route_hint",
    "anchor_distance_km",
    "promo_score",
    "exclusivity_cues",
    "commercial_cues",
)
CONTEXT_TOKENS = 64
_LINKER = CrossScriptLinker()


def mention_key(text: str) -> str:
    """Script-independent key so "زیرو پوائنٹ" and "Zero Point" count as one spot:
    transliterate, then keep the consonant skeleton (Urdu script omits short vowels)."""
    return consonant_skeleton(_LINKER.standardize(text))


def context_window(text: str, start: int, end: int, k: int = CONTEXT_TOKENS) -> str:
    toks = tokenize(text)
    left = [t.text for t in toks if t.end <= start][-k:]
    right = [t.text for t in toks if t.start >= end][:k]
    return " ".join([*left, "[", text[start:end], "]", *right])


def _cue_score(text: str, cues: set[str]) -> float:
    norm = normalize(text)
    return min(1.0, sum(1 for c in cues if c in norm or c in text) / 3)


def _anchor_distance_km(post: dict, gaz: Gazetteer) -> float:
    """km from the post's geotag to the nearest settlement; -1 when unknown."""
    if not post.get("geotag"):
        return -1.0
    lat, lng = post["geotag"]
    settlements = [e for e in gaz.entries if e.is_settlement] or gaz.entries
    if not settlements:
        return -1.0
    return min(haversine_m((lat, lng), (e.lat, e.lng)) for e in settlements) / 1000


def build_rows(posts: Sequence[dict], gaz: Gazetteer) -> list[dict]:
    """Annotated posts (with `mentions`) -> one M2 row per mention."""
    authors: dict[str, set[str]] = defaultdict(set)
    counts: dict[str, int] = defaultdict(int)
    for p in posts:
        for m in p.get("mentions", []):
            key = mention_key(m["text"])
            counts[key] += 1
            authors[key].add(p.get("author_hash") or p["id"])
    rows = []
    for p in posts:
        has_hint = float(any(s[2] == "ROUTE_HINT" for s in p.get("spans", [])))
        dist = _anchor_distance_km(p, gaz)
        promo = promo_score(p["text"])
        for i, m in enumerate(p.get("mentions", [])):
            key = mention_key(m["text"])
            feats = {
                "osm_match_score": gaz.best_score(m["text"]),
                "google_match": float(m.get("google_match", 0.0)),
                "mention_count": math.log1p(counts[key]),
                "distinct_authors": math.log1p(len(authors[key])),
                "has_route_hint": has_hint,
                "anchor_distance_km": dist,
                "promo_score": promo,
                "exclusivity_cues": _cue_score(p["text"], EXCLUSIVITY_CUES),
                "commercial_cues": _cue_score(p["text"], COMMERCIAL_CUES),
            }
            rows.append(
                {
                    "id": f"{p['id']}#{i}",
                    "post_id": p["id"],
                    "author_hash": p.get("author_hash", ""),
                    "mention": m["text"],
                    "context": context_window(p["text"], m["start"], m["end"]),
                    "tabular": [feats[f] for f in TABULAR],
                    "label": m.get("cls"),
                    "worthy": int(bool(m.get("worthy", False))),
                    "script": p.get("script", "unknown"),
                    "region": p.get("region", "unknown"),
                    "label_source": p.get("label_source", "unknown"),
                    "entity_holdout": bool(p.get("entity_holdout", False)),
                    "split": p.get("split"),
                }
            )
    return rows
