"""Build a gazetteer of KNOWN places from OpenStreetMap (anything here is not 'hidden').

    python pipelines/osm_gazetteer.py --region swat-malam-jabba --out ml/data/gazetteer.csv
"""

from __future__ import annotations

import argparse
import csv

import httpx

from common import REGIONS

OVERPASS = "https://overpass-api.de/api/interpreter"
# Overpass answers 406 to the default python-httpx User-Agent
HEADERS = {"User-Agent": "UnmappedResearchBot/0.1 (student research)"}
QUERY = """
[out:json][timeout:120];
(
  node["name"]["tourism"]({bbox});
  node["name"]["natural"~"peak|waterfall|water|spring|cave_entrance"]({bbox});
  node["name"]["place"~"town|village|hamlet|locality"]({bbox});
  way["name"]["natural"="water"]({bbox});
  way["name"]["leisure"="park"]({bbox});
);
out center tags;
"""


def fetch(bbox: tuple[float, float, float, float]) -> list[dict]:
    q = QUERY.replace("{bbox}", ",".join(map(str, bbox)))
    r = httpx.post(OVERPASS, data={"data": q}, headers=HEADERS, timeout=180)
    r.raise_for_status()
    rows = []
    for el in r.json()["elements"]:
        lat = el.get("lat") or el.get("center", {}).get("lat")
        lng = el.get("lon") or el.get("center", {}).get("lon")
        tags = el.get("tags", {})
        kind = (
            tags.get("tourism") or tags.get("natural") or tags.get("place") or tags.get("leisure") or "place"
        )
        for key in ("name", "name:en", "name:ur", "alt_name"):
            if tags.get(key) and lat and lng:
                rows.append({"name": tags[key], "lat": lat, "lng": lng, "kind": kind})
    return rows


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--region", choices=REGIONS, required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    rows = fetch(REGIONS[a.region])
    with open(a.out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["name", "lat", "lng", "kind"])
        w.writeheader()
        w.writerows(rows)
    print(f"{len(rows)} names → {a.out}")
