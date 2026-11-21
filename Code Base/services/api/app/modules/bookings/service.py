from __future__ import annotations

import secrets
import uuid
from datetime import UTC, datetime

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.enums import BookingStatus, BookingType
from app.core.errors import DomainValidationError, NotFoundError
from app.modules.bookings.models import Booking
from app.modules.bookings.repository import BookingRepository
from app.modules.bookings.schemas import BookingCreate, BookingOut, ExperienceOut, GuideOut
from app.modules.users.models import User


def _booking_code() -> str:
    stamp = datetime.now(UTC).strftime("%Y%m%d")
    return f"UNM-{stamp}-{secrets.token_hex(3).upper()}"


class BookingService:
    def __init__(self, session: AsyncSession) -> None:
        self.s = session
        self.repo = BookingRepository(session)

    async def list_guides(
        self, region_id: uuid.UUID | None = None, q: str | None = None, limit: int = 100
    ) -> list[GuideOut]:
        return [GuideOut.model_validate(g) for g in await self.repo.list_guides(region_id, q, limit)]

    async def get_guide(self, guide_id: uuid.UUID) -> GuideOut:
        g = await self.repo.get_guide(guide_id)
        if g is None or not g.is_active or not g.is_verified:
            raise NotFoundError("Guide not found", code="guide_not_found")
        return GuideOut.model_validate(g)

    async def list_experiences(
        self,
        region_id: uuid.UUID | None = None,
        category: str | None = None,
        featured_only: bool = False,
        limit: int = 100,
    ) -> list[ExperienceOut]:
        return [
            ExperienceOut.model_validate(e)
            for e in await self.repo.list_experiences(region_id, category, featured_only, limit)
        ]

    async def get_experience(self, id_or_slug: uuid.UUID | str) -> ExperienceOut:
        """Look up by UUID (mobile) or slug (API spec / shareable links)."""
        if isinstance(id_or_slug, uuid.UUID):
            e = await self.repo.get_experience(id_or_slug)
        else:
            try:
                e = await self.repo.get_experience(uuid.UUID(id_or_slug))
            except ValueError:
                e = await self.repo.get_experience_by_slug(id_or_slug)
        if e is None or not e.is_active:
            raise NotFoundError("Experience not found", code="experience_not_found")
        return ExperienceOut.model_validate(e)

    async def _enrich(self, b: Booking) -> BookingOut:
        item_title: str | None = None
        if b.guide_id:
            g = await self.repo.get_guide(b.guide_id)
            item_title = f"Guide: {g.full_name}" if g else None
        elif b.experience_id:
            e = await self.repo.get_experience(b.experience_id)
            item_title = e.title if e else None
        u = await self.s.get(User, b.user_id)
        out = BookingOut.model_validate(b)
        out.item_title = item_title
        out.customer_name = u.full_name if u else None
        return out

    async def create_booking(self, user_id: uuid.UUID, data: BookingCreate) -> BookingOut:
        region_id: uuid.UUID
        total_pkr: int
        days = data.days

        if data.booking_type == BookingType.GUIDE:
            assert data.guide_id is not None
            guide = await self.repo.get_guide(data.guide_id)
            if guide is None or not guide.is_active or not guide.is_verified:
                raise NotFoundError("Guide not found", code="guide_not_found")
            region_id = guide.region_id
            total_pkr = guide.daily_rate_pkr * data.days
        else:
            assert data.experience_id is not None
            exp = await self.repo.get_experience(data.experience_id)
            if exp is None or not exp.is_active:
                raise NotFoundError("Experience not found", code="experience_not_found")
            region_id = exp.region_id
            days = exp.duration_days
            total_pkr = exp.price_pkr * data.guests

        commission_pkr = (total_pkr * settings.platform_commission_pct) // 100
        booking = await self.repo.add_booking(
            Booking(
                booking_code=_booking_code(),
                user_id=user_id,
                region_id=region_id,
                booking_type=data.booking_type,
                guide_id=data.guide_id,
                experience_id=data.experience_id,
                start_date=data.start_date,
                guests=data.guests,
                days=days,
                total_pkr=total_pkr,
                commission_pkr=commission_pkr,
                status=BookingStatus.CONFIRMED,
                notes=data.notes,
            )
        )
        return await self._enrich(booking)

    async def list_user_bookings(self, user_id: uuid.UUID, limit: int = 100) -> list[BookingOut]:
        items = await self.repo.list_user_bookings(user_id, limit)
        return [await self._enrich(b) for b in items]

    async def get_user_booking(self, user_id: uuid.UUID, booking_id: uuid.UUID) -> BookingOut:
        """Owner-only. Someone else's booking is reported as not found (no existence leak)."""
        b = await self.repo.get_booking(booking_id)
        if b is None or b.user_id != user_id:
            raise NotFoundError("Booking not found", code="booking_not_found")
        return await self._enrich(b)

    async def list_all_bookings(self, limit: int = 100) -> list[BookingOut]:
        items = await self.repo.list_all_bookings(limit)
        return [await self._enrich(b) for b in items]

    async def cancel_user_booking(self, user_id: uuid.UUID, booking_id: uuid.UUID) -> BookingOut:
        b = await self.repo.get_booking(booking_id)
        if b is None or b.user_id != user_id:
            raise NotFoundError("Booking not found", code="booking_not_found")
        if b.status == BookingStatus.COMPLETED:
            raise DomainValidationError("Completed booking cannot be cancelled", code="booking_completed")
        b.status = BookingStatus.CANCELLED
        await self.s.flush()
        return await self._enrich(b)

    async def update_status_admin(self, booking_id: uuid.UUID, status: BookingStatus) -> BookingOut:
        b = await self.repo.get_booking(booking_id)
        if b is None:
            raise NotFoundError("Booking not found", code="booking_not_found")
        b.status = status
        await self.s.flush()
        return await self._enrich(b)
