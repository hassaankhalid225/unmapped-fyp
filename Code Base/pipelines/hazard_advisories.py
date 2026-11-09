"""Turn advisory text (NDMA/PMD/NHMP posts) into DRAFT hazard alerts for moderator review.

    python pipelines/hazard_advisories.py advisory.txt > drafts.json
No public APIs exist for these feeds (Documentation/03 §9) — a moderator confirms each draft in the admin panel.
"""

from __future__ import annotations

import json
import re
import sys

# Places we can geolocate from advisories → (lat, lng). Extend from the gazetteer.
KNOWN = {
    "murree": (33.907, 73.394), "galiyat": (34.07, 73.38), "nathia gali": (34.073, 73.381),
    "swat": (34.78, 72.36), "malam jabba": (34.80, 72.57), "kalam": (35.49, 72.58), "bahrain": (35.21, 72.55),
    "naran": (34.91, 73.65), "babusar": (35.15, 74.05), "karakoram highway": (35.0, 73.2), "kkh": (35.0, 73.2),
}
TYPES = [
    ("landslide", r"landslid|land slid|road blocked by debris"),
    ("snow", r"snow|snowfall|icy|black ice"),
    ("flood", r"flood|flash flood|glof|torrent"),
    ("road_closure", r"closed|closure|blocked|suspended for traffic"),
    ("weather_warning", r"heavy rain|thunder|storm|wind"),
]
SEVERITY = [("danger", r"closed|blocked|flash flood|glof|avoid travel"), ("warning", r"expected|likely|caution|advis")]


def parse(text: str) -> list[dict]:
    low = text.lower()
    hz_type = next((t for t, rx in TYPES if re.search(rx, low)), "other")
    severity = next((s for s, rx in SEVERITY if re.search(rx, low)), "info")
    drafts = []
    for name, (lat, lng) in KNOWN.items():
        if name in low:
            drafts.append({
                "type": hz_type, "severity": severity,
                "title": f"{hz_type.replace('_', ' ').title()} — {name.title()}",
                "description": text.strip()[:500],
                "geometry": {"type": "Point", "coordinates": [lng, lat]},
                "source": "ndma",
            })
    return drafts


if __name__ == "__main__":
    print(json.dumps(parse(open(sys.argv[1], encoding="utf-8").read()), indent=2))
