"""Resolve a place mention to (lat, lng, uncertainty) — never publishes; feeds human verification."""

from __future__ import annotations

from dataclasses import dataclass
from statistics import median

from unmapped_ml.geocode.gazetteer import Gazetteer
from unmapped_ml.geocode.route_hints import RouteHint

DEFAULT_UNCERTAINTY_M = 5000
GEOTAG_UNCERTAINTY_M = 750


@dataclass(slots=True)
class Resolution:
    lat: float | None
    lng: float | None
    uncertainty_m: int
    method: str
    confidence: float


def resolve(
    name: str,
    gazetteer: Gazetteer,
    *,
    anchors: list[str] | None = None,
    geotags: list[tuple[float, float]] | None = None,
    hint: RouteHint | None = None,
) -> Resolution:
    # 1. Known place → it is not hidden; exact coordinates.
    if (hit := gazetteer.match(name)) is not None:
        e, s = hit
        return Resolution(e.lat, e.lng, 100, "gazetteer", s)
    # 2. Geotags from several posts agree → median point.
    if geotags:
        return Resolution(
            median(g[0] for g in geotags),
            median(g[1] for g in geotags),
            GEOTAG_UNCERTAINTY_M if len(geotags) > 1 else GEOTAG_UNCERTAINTY_M * 2,
            "geotags",
            min(0.9, 0.5 + 0.1 * len(geotags)),
        )
    # 3. Anchor + route hint → anchor position, radius = hinted distance.
    for a in anchors or []:
        if (hit := gazetteer.match(a)) is not None:
            e, s = hit
            radius = int(hint.distance_m) if hint and hint.distance_m else DEFAULT_UNCERTAINTY_M
            return Resolution(
                e.lat,
                e.lng,
                max(500, radius),
                "anchor+hint" if hint and hint.distance_m else "anchor",
                s * 0.6,
            )
    return Resolution(None, None, DEFAULT_UNCERTAINTY_M, "unresolved", 0.0)
