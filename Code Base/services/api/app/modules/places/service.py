from __future__ import annotations

import uuid

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.errors import NotFoundError
from app.core.validation import decode_cursor
from app.modules.places.repository import PlaceRepository
from app.modules.places.schemas import Page, PhotoOut, PlaceDetail, PlaceSummary
from app.modules.verification.models import Review


def to_summary(row) -> PlaceSummary:
    p = row.Place
    return PlaceSummary(
        id=p.id,
        name=p.name,
        name_ur=p.name_ur,
        category=p.category,
        lat=row.lat,
        lng=row.lng,
        is_hidden=p.is_hidden,
        credibility=round(p.credibility, 3),
        safety_tier=p.safety_tier,
        thumbnail=p.photos[0].url if p.photos else None,
    )


class PlaceService:
    def __init__(self, session: AsyncSession) -> None:
        self.s = session
        self.repo = PlaceRepository(session)

    async def list(self, *, limit: int, cursor: str | None, **filters) -> Page[PlaceSummary]:
        after = decode_cursor(cursor)
        rows = await self.repo.list(limit=limit, after_id=after, **filters)
        has_more = len(rows) > limit
        rows = rows[:limit]
        return Page[PlaceSummary](
            items=[to_summary(r) for r in rows],
            next_cursor=str(rows[-1].Place.id) if has_more and rows else None,
        )

    async def nearby(self, lat: float, lng: float, radius_m: int) -> list[PlaceSummary]:
        return [to_summary(r) for r in await self.repo.nearby(lat, lng, radius_m)]

    async def detail(self, place_id: uuid.UUID, *, include_unverified: bool = False) -> PlaceDetail:
        """Public callers only ever see verified, active places; admin passes include_unverified."""
        row = await (self.repo.get(place_id) if include_unverified else self.repo.get_visible(place_id))
        if row is None:
            raise NotFoundError("Place not found", code="place_not_found")
        avg, cnt = (
            await self.s.execute(
                select(func.avg(Review.rating), func.count(Review.id)).where(
                    Review.place_id == place_id, ~Review.is_hidden
                )
            )
        ).one()
        p = row.Place
        base = to_summary(row).model_dump()
        return PlaceDetail(
            **base,
            description=p.description,
            access_difficulty=p.access_difficulty,
            best_months=p.best_months or [],
            visit_duration_min=p.visit_duration_min,
            opening_hours=p.opening_hours,
            entry_fee_pkr=p.entry_fee_pkr,
            photos=[PhotoOut.model_validate(ph) for ph in p.photos],
            rating_avg=round(float(avg), 2) if avg is not None else None,
            rating_count=cnt,
            verification_status=p.verification_status,
        )
