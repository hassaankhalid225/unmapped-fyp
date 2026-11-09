from __future__ import annotations

import math

R = 6_371_000.0


def haversine_m(a: tuple[float, float], b: tuple[float, float]) -> float:
    la1, la2 = math.radians(a[0]), math.radians(b[0])
    h = (
        math.sin((la2 - la1) / 2) ** 2
        + math.cos(la1) * math.cos(la2) * math.sin(math.radians(b[1] - a[1]) / 2) ** 2
    )
    return 2 * R * math.asin(math.sqrt(h))


def centroid(points: list[tuple[float, float]]) -> tuple[float, float]:
    return (sum(p[0] for p in points) / len(points), sum(p[1] for p in points) / len(points))


def spread_m(points: list[tuple[float, float]]) -> float:
    """Mean distance from centroid — geotag agreement feature."""
    if len(points) < 2:
        return 0.0
    c = centroid(points)
    return sum(haversine_m(c, p) for p in points) / len(points)
