"""OSRM /table client → TravelMatrix (with Redis cache and haversine fallback)."""

from __future__ import annotations

import hashlib
from collections.abc import Sequence

from app.core.cache import cache_get, cache_set
from app.core.config import settings
from app.core.logging import logger
from app.integrations.http import http_client
from app.ml.adapters import travel_time_corrector
from app.planner.matrix import HaversineMatrixProvider, TravelMatrix
from app.planner.models import GeoPoint

OSRM_PROFILE = {"car": "driving", "suv_4x4": "driving", "motorbike": "driving", "public": "driving"}


def _key(points: Sequence[GeoPoint], vehicle: str) -> str:
    raw = vehicle + "|" + ";".join(f"{p.lat:.5f},{p.lng:.5f}" for p in points)
    return "osrm:table:" + hashlib.sha1(raw.encode()).hexdigest()


async def build_matrix(points: Sequence[GeoPoint], vehicle: str) -> TravelMatrix:
    if not settings.osrm_url or len(points) < 2:
        return HaversineMatrixProvider().build(points, vehicle)
    key = _key(points, vehicle)
    cached = await cache_get(key)
    if cached:
        return TravelMatrix(seconds=cached["s"], meters=cached["m"])
    coords = ";".join(f"{p.lng},{p.lat}" for p in points)
    url = f"{settings.osrm_url}/table/v1/{OSRM_PROFILE.get(vehicle, 'driving')}/{coords}"
    try:
        r = await http_client().get(url, params={"annotations": "duration,distance"})
        r.raise_for_status()
        data = r.json()
        secs = [[round(x or 0) for x in row] for row in data["durations"]]
        mets = [[round(x or 0) for x in row] for row in data["distances"]]
    except Exception as e:
        logger.warning("osrm_failed_fallback_haversine", error=str(e))
        return HaversineMatrixProvider().build(points, vehicle)
    secs = travel_time_corrector().correct(secs, mets, vehicle)
    await cache_set(key, {"s": secs, "m": mets}, settings.matrix_cache_ttl_s)
    return TravelMatrix(seconds=secs, meters=mets)
