"""Known-place gazetteer (OSM/GeoNames/seed places) with fuzzy matching.

Build the full gazetteer from the Pakistan OSM extract with `pipelines/osm_gazetteer.py`.
"""

from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path

from rapidfuzz import fuzz, process

from unmapped_ml.text.normalize import normalize


@dataclass(frozen=True, slots=True)
class GazEntry:
    name: str
    lat: float
    lng: float
    kind: str = "place"


class Gazetteer:
    def __init__(self, entries: list[GazEntry]) -> None:
        self.entries = entries
        self._keys = [normalize(e.name) for e in entries]

    @classmethod
    def from_csv(cls, path: str | Path) -> Gazetteer:
        with open(path, encoding="utf-8") as f:
            return cls(
                [
                    GazEntry(r["name"], float(r["lat"]), float(r["lng"]), r.get("kind", "place"))
                    for r in csv.DictReader(f)
                ]
            )

    def match(self, name: str, min_score: float = 85) -> tuple[GazEntry, float] | None:
        if not self.entries:
            return None
        hit = process.extractOne(normalize(name), self._keys, scorer=fuzz.token_set_ratio)
        if hit is None or hit[1] < min_score:
            return None
        return self.entries[hit[2]], hit[1] / 100

    def find_in_text(self, text: str, min_score: float = 90) -> list[tuple[GazEntry, float]]:
        """Anchors mentioned anywhere in the text (partial match)."""
        t = normalize(text)
        out = []
        for e, key in zip(self.entries, self._keys, strict=True):
            s = fuzz.partial_ratio(key, t) if len(key) >= 4 else 0
            if s >= min_score:
                out.append((e, s / 100))
        return sorted(out, key=lambda x: -x[1])
