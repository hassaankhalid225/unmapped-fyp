"""Group mentions of the same spot across posts (name similarity + distance)."""

from __future__ import annotations

from rapidfuzz import fuzz

from unmapped_ml.data.schemas import Candidate
from unmapped_ml.geocode.geo import haversine_m
from unmapped_ml.text.normalize import normalize

NAME_SIM = 85
MAX_DIST_M = 3000


def same_spot(a: Candidate, b: Candidate) -> bool:
    if fuzz.token_set_ratio(normalize(a.name), normalize(b.name)) < NAME_SIM:
        return False
    if a.lat is None or b.lat is None:
        return True
    return haversine_m((a.lat, a.lng), (b.lat, b.lng)) <= MAX_DIST_M  # type: ignore[arg-type]


def merge(cands: list[Candidate]) -> list[Candidate]:
    out: list[Candidate] = []
    for c in cands:
        for o in out:
            if same_spot(o, c):
                o.post_ids += c.post_ids
                o.authors |= c.authors
                o.sources |= c.sources
                o.geotags += c.geotags
                o.snippets += c.snippets
                o.route_hints += c.route_hints
                if o.lat is None or (c.lat is not None and c.uncertainty_m < o.uncertainty_m):
                    o.lat, o.lng, o.uncertainty_m = c.lat, c.lng, c.uncertainty_m
                o.hidden_prob = max(o.hidden_prob, c.hidden_prob)
                break
        else:
            out.append(c)
    return out


cluster_candidates = merge

__all__ = ["cluster_candidates", "merge", "same_spot"]
