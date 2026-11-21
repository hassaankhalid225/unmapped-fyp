from __future__ import annotations

import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.validation import like_pattern
from app.modules.bookings.models import Booking, Experience, Guide


class BookingRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.s = session

    async def list_guides(
        self, region_id: uuid.UUID | None = None, q: str | None = None, limit: int = 100
    ) -> list[Guide]:
        stmt = select(Guide).where(Guide.is_active.is_(True), Guide.is_verified.is_(True))
        if region_id:
            stmt = stmt.where(Guide.region_id == region_id)
        if q:
            stmt = stmt.where(Guide.full_name.ilike(like_pattern(q), escape="\\"))
        stmt = stmt.order_by(Guide.rating.desc(), Guide.trips_completed.desc()).limit(limit)
        return list((await self.s.scalars(stmt)).all())

    async def get_guide(self, guide_id: uuid.UUID) -> Guide | None:
        return await self.s.get(Guide, guide_id)

    async def list_experiences(
        self,
        region_id: uuid.UUID | None = None,
        category: str | None = None,
        featured_only: bool = False,
        limit: int = 100,
    ) -> list[Experience]:
        stmt = select(Experience).where(Experience.is_active.is_(True))
        if region_id:
            stmt = stmt.where(Experience.region_id == region_id)
        if category:
            # Case-insensitive exact match; wildcards stripped so the filter cannot become a scan.
            stmt = stmt.where(Experience.category.ilike(category.replace("%", "").replace("_", "")))
        if featured_only:
            stmt = stmt.where(Experience.is_featured.is_(True))
        stmt = stmt.order_by(Experience.is_featured.desc(), Experience.rating.desc()).limit(limit)
        return list((await self.s.scalars(stmt)).all())

    async def get_experience(self, exp_id: uuid.UUID) -> Experience | None:
        return await self.s.get(Experience, exp_id)

    async def get_experience_by_slug(self, slug: str) -> Experience | None:
        return await self.s.scalar(select(Experience).where(Experience.slug == slug))

    async def add_booking(self, booking: Booking) -> Booking:
        self.s.add(booking)
        await self.s.flush()
        return booking

    async def get_booking(self, booking_id: uuid.UUID) -> Booking | None:
        return await self.s.get(Booking, booking_id)

    async def list_user_bookings(self, user_id: uuid.UUID, limit: int = 100) -> list[Booking]:
        stmt = (
            select(Booking).where(Booking.user_id == user_id).order_by(Booking.created_at.desc()).limit(limit)
        )
        return list((await self.s.scalars(stmt)).all())

    async def list_all_bookings(self, limit: int = 100) -> list[Booking]:
        stmt = select(Booking).order_by(Booking.created_at.desc()).limit(limit)
        return list((await self.s.scalars(stmt)).all())
