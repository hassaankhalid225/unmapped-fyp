"""OSRM /table client → TravelMatrix (with Redis cache and haversine fallback)."""

from __future__ import annotations

import hashlib
from collections.abc import Sequence
from datetime import datetime

from app.core.cache import cache_get, cache_set
from app.core.config import settings
from app.core.logging import logger
from app.integrations.http import http_client
from app.ml.adapters import travel_time_corrector
from app.planner.matrix import HaversineMatrixProvider, TravelMatrix
from app.planner.models import GeoPoint

OSRM_PROFILE = {"car": "driving", "suv_4x4": "driving", "motorbike": "driving", "public": "driving"}


def _key(points: Sequence[GeoPoint], vehicle: str, model_version: str, when: datetime | None) -> str:
    """Corrected times are cached, so the key holds everything the M4 correction depends on."""
    season = f"{when.month}-{when.hour}-{when.weekday() >= 5}" if when else ""
    raw = f"{vehicle}|{model_version}|{season}|" + ";".join(f"{p.lat:.5f},{p.lng:.5f}" for p in points)
    return "osrm:table:" + hashlib.sha1(raw.encode()).hexdigest()


async def build_matrix(
    points: Sequence[GeoPoint], vehicle: str, *, when: datetime | None = None
) -> TravelMatrix:
    """`when` = local travel time of the trip (M4 uses its month, hour and weekday)."""
    if not settings.osrm_url or len(points) < 2:
        return HaversineMatrixProvider().build(points, vehicle)
    corrector = travel_time_corrector()
    key = _key(points, vehicle, corrector.version, when)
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
    secs = corrector.correct(secs, mets, vehicle, points=[(p.lat, p.lng) for p in points], when=when)
    await cache_set(key, {"s": secs, "m": mets}, settings.matrix_cache_ttl_s)
    return TravelMatrix(seconds=secs, meters=mets)


async def fetch_route_geometry(points: Sequence[GeoPoint], vehicle: str = "car") -> list[list[float]]:
    """Fetch high-resolution road polylines from OSRM /route endpoint.

    Returns list of [lat, lng] coordinates.
    """
    if len(points) < 2:
        return [[p.lat, p.lng] for p in points]

    key = (
        "osrm:route:"
        + hashlib.sha1(
            (vehicle + "|" + ";".join(f"{p.lat:.5f},{p.lng:.5f}" for p in points)).encode()
        ).hexdigest()
    )
    cached = await cache_get(key)
    if cached and isinstance(cached, dict) and "coords" in cached:
        return cached["coords"]

    coords = ";".join(f"{p.lng},{p.lat}" for p in points)
    base_url = settings.osrm_url or "https://router.project-osrm.org"
    url = f"{base_url}/route/v1/{OSRM_PROFILE.get(vehicle, 'driving')}/{coords}"

    try:
        r = await http_client().get(url, params={"overview": "full", "geometries": "geojson"})
        r.raise_for_status()
        data = r.json()
        routes = data.get("routes", [])
        if routes:
            # geojson coordinates are [lng, lat] -> convert to [lat, lng]
            geojson_pts = routes[0].get("geometry", {}).get("coordinates", [])
            lat_lngs = [[round(pt[1], 5), round(pt[0], 5)] for pt in geojson_pts]
            if lat_lngs:
                await cache_set(key, {"coords": lat_lngs}, settings.matrix_cache_ttl_s)
                return lat_lngs
    except Exception as e:
        logger.debug("osrm_route_geometry_failed", error=str(e))

    # Fallback: return sequence of stops
    return [[p.lat, p.lng] for p in points]
