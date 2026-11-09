"""M3 features. Column order is the model contract — append only."""

from __future__ import annotations

from datetime import UTC, date, datetime

from unmapped_ml.data.schemas import Candidate
from unmapped_ml.geocode.geo import spread_m
from unmapped_ml.text.normalize import promo_score

FEATURES = [
    "mention_count",
    "distinct_authors",
    "source_diversity",
    "geotag_count",
    "geotag_spread_m",
    "promo_score",
    "has_route_hint",
    "hidden_prob",
    "days_since_last",
    "checkins",
]


def candidate_features(
    c: Candidate, *, checkins: int = 0, last_date: str | None = None, today: date | None = None
) -> dict[str, float]:
    today = today or datetime.now(UTC).date()
    days = (today - date.fromisoformat(last_date)).days if last_date else 365
    promo = max((promo_score(s) for s in c.snippets), default=0.0)
    return {
        "mention_count": float(len(c.post_ids)),
        "distinct_authors": float(len(c.authors)),
        "source_diversity": float(len(c.sources)),
        "geotag_count": float(len(c.geotags)),
        "geotag_spread_m": spread_m(c.geotags) if c.geotags else 5000.0,
        "promo_score": promo,
        "has_route_hint": float(bool(c.route_hints)),
        "hidden_prob": c.hidden_prob,
        "days_since_last": float(days),
        "checkins": float(checkins),
    }


def rule_score(f: dict[str, float]) -> float:
    """Transparent baseline used until M3 is trained (and as the paper's baseline)."""
    s = 0.25
    s += min(0.3, 0.08 * f["distinct_authors"])
    s += min(0.1, 0.05 * f["source_diversity"])
    s += 0.1 if f["geotag_count"] >= 2 and f["geotag_spread_m"] < 1500 else 0
    s += min(0.2, 0.05 * f["checkins"])
    s += 0.05 if f["has_route_hint"] else 0
    s -= 0.3 * f["promo_score"]
    s -= 0.1 if f["days_since_last"] > 730 else 0
    return max(0.0, min(1.0, s))
