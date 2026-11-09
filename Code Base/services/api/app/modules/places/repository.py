from __future__ import annotations

import uuid

from sqlalchemy import Select, any_, func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.enums import VerificationStatus
from app.modules.places.models import Place, PlaceAlias

LAT = func.ST_Y(func.ST_GeomFromWKB(func.ST_AsBinary(Place.location))).label("lat")
LNG = func.ST_X(func.ST_GeomFromWKB(func.ST_AsBinary(Place.location))).label("lng")


class PlaceRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.s = session

    def _base(self, verified_only: bool) -> Select:
        q = select(Place, LAT, LNG).where(Place.is_active)
        if verified_only:
            q = q.where(Place.verification_status == VerificationStatus.VERIFIED)
        return q

    async def get(self, place_id: uuid.UUID):
        return (await self.s.execute(self._base(False).where(Place.id == place_id))).first()

    async def get_model(self, place_id: uuid.UUID) -> Place | None:
        return await self.s.get(Place, place_id)

    async def list(
        self,
        *,
        region_id: uuid.UUID | None = None,
        category: str | None = None,
        hidden: bool | None = None,
        q: str | None = None,
        verified_only: bool = True,
        limit: int = 20,
        after_id: uuid.UUID | None = None,
    ):
        stmt = self._base(verified_only)
        if region_id:
            stmt = stmt.where(Place.region_id == region_id)
        if category:
            stmt = stmt.where(Place.category == category)
        if hidden is not None:
            stmt = stmt.where(Place.is_hidden == hidden)
        if q:
            alias_match = select(PlaceAlias.place_id).where(PlaceAlias.alias.ilike(f"%{q}%"))
            stmt = stmt.where(
                or_(Place.name.ilike(f"%{q}%"), Place.name_ur.ilike(f"%{q}%"), Place.id.in_(alias_match))
            )
        if after_id:
            stmt = stmt.where(Place.id > after_id)
        stmt = stmt.order_by(Place.id).limit(limit + 1)
        return list((await self.s.execute(stmt)).all())

    async def nearby(self, lat: float, lng: float, radius_m: int, limit: int = 50):
        pt = func.ST_GeogFromText(f"SRID=4326;POINT({lng} {lat})")
        stmt = (
            self._base(True)
            .where(func.ST_DWithin(Place.location, pt, radius_m))
            .order_by(func.ST_Distance(Place.location, pt))
            .limit(limit)
        )
        return list((await self.s.execute(stmt)).all())

    async def candidates_for_trip(self, region_id: uuid.UUID, month: int):
        stmt = self._base(True).where(
            Place.region_id == region_id,
            or_(Place.best_months == [], month == any_(Place.best_months)),
        )
        return list((await self.s.execute(stmt)).all())

    async def distance_m(self, place_id: uuid.UUID, lat: float, lng: float) -> float | None:
        pt = func.ST_GeogFromText(f"SRID=4326;POINT({lng} {lat})")
        return await self.s.scalar(select(func.ST_Distance(Place.location, pt)).where(Place.id == place_id))

    async def add(self, place: Place) -> Place:
        self.s.add(place)
        await self.s.flush()
        return place
