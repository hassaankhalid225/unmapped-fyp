"""Parse Roman-Urdu/English route hints ("Malam Jabba se 20 min upar") into distance estimates."""

from __future__ import annotations

import re
from dataclasses import dataclass

from unmapped_ml.text.normalize import normalize

MIN_RE = re.compile(r"(\d+)\s*(?:minute|min)")
HOUR_RE = re.compile(r"(\d+(?:\.\d+)?)\s*(?:hour|hr|ghanta)")
KM_RE = re.compile(r"(\d+(?:\.\d+)?)\s*(?:km|kilometer)")

# average speeds used to turn time into distance (m/min)
SPEED_M_PER_MIN = {"jeep": 250, "foot": 60, "car": 500}


@dataclass(slots=True)
class RouteHint:
    distance_m: float | None
    mode: str
    uphill: bool
    raw: list[str]


def parse(text: str) -> RouteHint:
    t = normalize(text)
    mode = (
        "jeep"
        if "jeep" in t
        else "foot"
        if any(w in t for w in ("trek", "hike", "paidal", "walk"))
        else "car"
    )
    raw: list[str] = []
    dist: float | None = None
    if m := KM_RE.search(t):
        dist = float(m.group(1)) * 1000
        raw.append(m.group(0))
    elif m := MIN_RE.search(t):
        dist = int(m.group(1)) * SPEED_M_PER_MIN[mode]
        raw.append(m.group(0))
    elif m := HOUR_RE.search(t):
        dist = float(m.group(1)) * 60 * SPEED_M_PER_MIN[mode]
        raw.append(m.group(0))
    return RouteHint(distance_m=dist, mode=mode, uphill="upar" in t or "top" in t, raw=raw)
