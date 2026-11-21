"""GPS traces (GPX) -> M4 training legs.

    python -m unmapped_ml.travel_time.traces --gpx "data/raw/gpx/*.gpx" \\
        --vehicle car --osrm http://localhost:5000 --out data/processed/legs.csv

1. Detect stops: the traveller stays within STOP_RADIUS_M for >= STOP_MIN_S.
2. Each pair of consecutive stops is a leg: actual_s = arrival(next) - departure(prev).
3. OSRM is queried for the same origin/destination -> osrm_s, osrm_m.
Only consented app traces and public GPX are used (Research/07).
"""

from __future__ import annotations

import argparse
import glob
import itertools
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from datetime import datetime

import pandas as pd

from unmapped_ml.geocode.geo import haversine_m
from unmapped_ml.travel_time.features import od_features

STOP_RADIUS_M = 150
STOP_MIN_S = 600
MIN_LEG_M = 1000


@dataclass(slots=True)
class Point:
    lat: float
    lng: float
    t: datetime
    ele: float | None


@dataclass(slots=True)
class Stop:
    lat: float
    lng: float
    ele: float | None
    arrive: datetime
    depart: datetime


def _child(el: ET.Element, tag: str) -> ET.Element | None:
    for c in el:
        if c.tag.rsplit("}", 1)[-1] == tag:
            return c
    return None


def read_gpx(path: str) -> list[Point]:
    pts = []
    for el in ET.parse(path).getroot().iter():
        if el.tag.rsplit("}", 1)[-1] != "trkpt":
            continue
        t, e = _child(el, "time"), _child(el, "ele")
        if t is None or not t.text:
            continue
        pts.append(
            Point(
                float(el.get("lat", 0)),
                float(el.get("lon", 0)),
                datetime.fromisoformat(t.text.strip()),
                float(e.text) if e is not None and e.text else None,
            )
        )
    return sorted(pts, key=lambda p: p.t)


def detect_stops(points: list[Point]) -> list[Stop]:
    stops: list[Stop] = []
    i = 0
    while i < len(points):
        j = i
        while (
            j + 1 < len(points)
            and haversine_m((points[i].lat, points[i].lng), (points[j + 1].lat, points[j + 1].lng))
            <= STOP_RADIUS_M
        ):
            j += 1
        dwell = (points[j].t - points[i].t).total_seconds()
        if dwell >= STOP_MIN_S or i == 0 or j == len(points) - 1:
            stops.append(Stop(points[i].lat, points[i].lng, points[i].ele, points[i].t, points[j].t))
        i = j + 1
    return stops


def osrm_route(base_url: str, a: Stop, b: Stop) -> tuple[float, float] | None:
    import httpx

    r = httpx.get(
        f"{base_url}/route/v1/driving/{a.lng},{a.lat};{b.lng},{b.lat}",
        params={"overview": "false"},
        timeout=20,
    )
    if r.status_code != 200 or not r.json().get("routes"):
        return None
    route = r.json()["routes"][0]
    return float(route["duration"]), float(route["distance"])


def legs(points: list[Point], trip_id: str, vehicle: str, osrm_url: str) -> list[dict]:
    rows = []
    stops = detect_stops(points)
    for a, b in itertools.pairwise(stops):
        if haversine_m((a.lat, a.lng), (b.lat, b.lng)) < MIN_LEG_M:
            continue
        osrm = osrm_route(osrm_url, a, b)
        if osrm is None:
            continue
        f = od_features(osrm[0], osrm[1], vehicle, a.depart, (a.lat, a.lng, a.ele), (b.lat, b.lng, b.ele))
        rows.append({**f, "actual_s": (b.arrive - a.depart).total_seconds(), "trip_id": trip_id})
    return rows


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--gpx", nargs="+", required=True)
    ap.add_argument("--vehicle", default="car")
    ap.add_argument("--osrm", default="http://localhost:5000")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    files = [f for pattern in a.gpx for f in glob.glob(pattern)]
    rows = [r for f in files for r in legs(read_gpx(f), f, a.vehicle, a.osrm)]
    pd.DataFrame(rows).to_csv(a.out, index=False)
    print(f"{len(rows)} legs from {len(files)} traces -> {a.out}")


if __name__ == "__main__":
    main()
