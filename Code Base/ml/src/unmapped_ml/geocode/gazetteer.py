"""Known-place gazetteer (OSM/GeoNames/seed places) with fuzzy matching.

Build the full gazetteer from the Pakistan OSM extract with `pipelines/osm_gazetteer.py`.
"""

from __future__ import annotations

import csv
import re
from dataclasses import dataclass
from pathlib import Path

from rapidfuzz import fuzz, process

from unmapped_ml.text.normalize import normalize

# Settlements and areas are reference points (ANCHOR); everything else is a visitable spot.
ANCHOR_KINDS = frozenset({"town", "village", "city", "region", "district"})


@dataclass(frozen=True, slots=True)
class GazEntry:
    name: str
    lat: float
    lng: float
    kind: str = "place"
    aliases: tuple[str, ...] = ()

    @property
    def is_settlement(self) -> bool:
        return self.kind in ANCHOR_KINDS

    @property
    def all_names(self) -> tuple[str, ...]:
        return (self.name, *self.aliases)


class Gazetteer:
    def __init__(self, entries: list[GazEntry]) -> None:
        self.entries = entries
        # one key per (entry, name variant) so Urdu-script aliases match too
        self._owner: list[int] = []
        self._keys: list[str] = []
        for i, e in enumerate(entries):
            for n in e.all_names:
                self._owner.append(i)
                self._keys.append(normalize(n))

    @classmethod
    def from_csv(cls, path: str | Path) -> Gazetteer:
        with open(path, encoding="utf-8") as f:
            return cls(
                [
                    GazEntry(
                        r["name"],
                        float(r["lat"]),
                        float(r["lng"]),
                        r.get("kind") or "place",
                        tuple(a.strip() for a in (r.get("aliases") or "").split("|") if a.strip()),
                    )
                    for r in csv.DictReader(f)
                ]
            )

    def match(self, name: str, min_score: float = 85) -> tuple[GazEntry, float] | None:
        if not self.entries:
            return None
        hit = process.extractOne(normalize(name), self._keys, scorer=fuzz.token_set_ratio)
        if hit is None or hit[1] < min_score:
            return None
        return self.entries[self._owner[hit[2]]], hit[1] / 100

    def best_score(self, name: str) -> float:
        """0..1 similarity to the closest known name (M2 feature `osm_match_score`)."""
        if not self.entries:
            return 0.0
        hit = process.extractOne(normalize(name), self._keys, scorer=fuzz.token_set_ratio)
        return 0.0 if hit is None else hit[1] / 100

    def nearest(self, lat: float, lng: float) -> tuple[GazEntry, float] | None:
        """Closest entry and its distance in metres."""
        from unmapped_ml.geocode.geo import haversine_m

        if not self.entries:
            return None
        best = min(self.entries, key=lambda e: haversine_m((lat, lng), (e.lat, e.lng)))
        return best, haversine_m((lat, lng), (best.lat, best.lng))

    def occurrences(self, text: str) -> list[tuple[int, int, GazEntry]]:
        """Exact (case-insensitive, word-bounded) occurrences of any name variant in raw text."""
        low = text.lower()
        out: list[tuple[int, int, GazEntry]] = []
        for e in self.entries:
            for n in sorted(e.all_names, key=len, reverse=True):
                pat = re.compile(rf"(?<![\w؀-ۿ]){re.escape(n.lower())}(?![\w؀-ۿ])")
                out.extend((m.start(), m.end(), e) for m in pat.finditer(low))
        return out

    def find_in_text(self, text: str, min_score: float = 90) -> list[tuple[GazEntry, float]]:
        """Anchors mentioned anywhere in the text (partial match)."""
        t = normalize(text)
        best: dict[int, float] = {}
        for owner, key in zip(self._owner, self._keys, strict=True):
            s = fuzz.partial_ratio(key, t) if len(key) >= 4 else 0
            if s >= min_score:
                best[owner] = max(best.get(owner, 0.0), s / 100)
        return sorted(((self.entries[i], s) for i, s in best.items()), key=lambda x: -x[1])
