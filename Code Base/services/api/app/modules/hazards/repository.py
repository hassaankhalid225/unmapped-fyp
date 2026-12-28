from __future__ import annotations

import json
import uuid

from geoalchemy2 import Geography
from sqlalchemy import cast, func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.hazards.models import HazardAlert

GEOJSON = func.ST_AsGeoJSON(HazardAlert.geom).label("geojson")
_ACTIVE = or_(HazardAlert.valid_to.is_(None), HazardAlert.valid_to > func.now())

DANGER_RADIUS_M = 300
MIN_DANGER_RADIUS_M, MAX_DANGER_RADIUS_M = 50, 5000


class HazardRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.s = session

    async def active_in_bbox(self, min_lng: float, min_lat: float, max_lng: float, max_lat: float):
        env = func.ST_MakeEnvelope(min_lng, min_lat, max_lng, max_lat, 4326)
        stmt = (
            select(HazardAlert, GEOJSON)
            .where(_ACTIVE, HazardAlert.valid_from <= func.now())
            .where(func.ST_Intersects(func.ST_GeomFromWKB(func.ST_AsBinary(HazardAlert.geom), 4326), env))
            .order_by(HazardAlert.severity.desc())
        )
        return list((await self.s.execute(stmt)).all())

    async def blocked_place_ids(
        self, place_ids: list[uuid.UUID], buffer_m: int | None = None
    ) -> set[uuid.UUID]:
        """Places within `buffer_m` (default: the radius set in the admin panel) of an active danger alert."""
        from app.modules.places.models import Place  # read-only cross-module query

        if not place_ids:
            return set()
        if buffer_m is None:
            buffer_m = await self._danger_radius_m()
        stmt = (
            select(Place.id)
            .join(HazardAlert, func.ST_DWithin(Place.location, HazardAlert.geom, buffer_m))
            .where(
                Place.id.in_(place_ids),
                _ACTIVE,
                HazardAlert.valid_from <= func.now(),
                HazardAlert.severity == "danger",
            )
        )
        return set((await self.s.execute(stmt)).scalars().all())

    async def _danger_radius_m(self) -> int:
        from app.modules.panel.models import AdminRecord  # read-only cross-module query

        saved = await self.s.scalar(
            select(AdminRecord.data["spatialEvictionRadiusMeters"].as_float()).where(
                AdminRecord.kind == "settings", AdminRecord.key == "platform"
            )
        )
        return int(min(max(saved, MIN_DANGER_RADIUS_M), MAX_DANGER_RADIUS_M)) if saved else DANGER_RADIUS_M

    async def add(self, alert: HazardAlert) -> HazardAlert:
        self.s.add(alert)
        await self.s.flush()
        return alert

    async def get(self, alert_id: uuid.UUID):
        return (await self.s.execute(select(HazardAlert, GEOJSON).where(HazardAlert.id == alert_id))).first()

    @staticmethod
    def geojson_to_geog(geometry: dict) -> object:
        return cast(func.ST_SetSRID(func.ST_GeomFromGeoJSON(json.dumps(geometry)), 4326), Geography)
