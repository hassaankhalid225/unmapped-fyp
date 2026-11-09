"""Travel-time/distance matrices.

Index 0 is always the trip start; index i (1..n) is spots[i-1].
"""

from __future__ import annotations

import math
from collections.abc import Sequence
from dataclasses import dataclass
from typing import Protocol

from app.planner import constants as C
from app.planner.models import GeoPoint

EARTH_RADIUS_M = 6_371_000.0


def haversine_m(a: GeoPoint, b: GeoPoint) -> float:
    lat1, lat2 = math.radians(a.lat), math.radians(b.lat)
    dlat = lat2 - lat1
    dlng = math.radians(b.lng - a.lng)
    h = math.sin(dlat / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlng / 2) ** 2
    return 2 * EARTH_RADIUS_M * math.asin(math.sqrt(h))


@dataclass(frozen=True, slots=True)
class TravelMatrix:
    seconds: list[list[int]]
    meters: list[list[int]]

    def t(self, i: int, j: int) -> int:
        return self.seconds[i][j]

    def d(self, i: int, j: int) -> int:
        return self.meters[i][j]


class MatrixProvider(Protocol):
    def build(self, points: Sequence[GeoPoint], vehicle_type: str) -> TravelMatrix: ...


class HaversineMatrixProvider:
    """Offline fallback: great-circle x road factor at an average hill speed."""

    def build(self, points: Sequence[GeoPoint], vehicle_type: str) -> TravelMatrix:
        speed_kmh = C.VEHICLE_SPEED_KMH.get(vehicle_type, C.VEHICLE_SPEED_KMH[C.DEFAULT_VEHICLE])
        mps = speed_kmh * 1000 / 3600
        n = len(points)
        sec = [[0] * n for _ in range(n)]
        met = [[0] * n for _ in range(n)]
        for i in range(n):
            for j in range(i + 1, n):
                dist = haversine_m(points[i], points[j]) * C.ROAD_FACTOR
                s = round(dist / mps)
                sec[i][j] = sec[j][i] = s
                met[i][j] = met[j][i] = round(dist)
        return TravelMatrix(seconds=sec, meters=met)
