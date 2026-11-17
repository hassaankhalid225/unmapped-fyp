from __future__ import annotations

import uuid
from datetime import UTC, datetime, timedelta

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.enums import BookingStatus, VerificationStatus
from app.modules.admin.models import AuditLog


class AuditService:
    def __init__(self, session: AsyncSession) -> None:
        self.s = session

    async def log(
        self, actor_id: uuid.UUID | None, action: str, entity: str, entity_id: uuid.UUID | None, diff: dict
    ) -> None:
        self.s.add(AuditLog(actor_id=actor_id, action=action, entity=entity, entity_id=entity_id, diff=diff))
        await self.s.flush()


class StatsService:
    def __init__(self, session: AsyncSession) -> None:
        self.s = session

    async def kpis(self) -> dict:
        # Local imports keep module boundaries one-directional (admin reads others).
        from app.modules.bookings.models import Booking
        from app.modules.hazards.models import HazardAlert
        from app.modules.places.models import Place
        from app.modules.trips.models import Trip
        from app.modules.users.models import User
        from app.modules.verification.models import CheckIn, SpotCandidate

        async def count(stmt) -> int:
            return int(await self.s.scalar(stmt) or 0)

        places_by_status = dict(
            (k.value, v)
            for k, v in (
                await self.s.execute(
                    select(Place.verification_status, func.count()).group_by(Place.verification_status)
                )
            ).all()
        )
        candidates_by_status = dict(
            (k.value, v)
            for k, v in (
                await self.s.execute(
                    select(SpotCandidate.status, func.count()).group_by(SpotCandidate.status)
                )
            ).all()
        )
        total_revenue_pkr = int(
            await self.s.scalar(
                select(func.coalesce(func.sum(Booking.total_pkr), 0)).where(
                    Booking.status != BookingStatus.CANCELLED
                )
            )
            or 0
        )
        total_commission_pkr = int(
            await self.s.scalar(
                select(func.coalesce(func.sum(Booking.commission_pkr), 0)).where(
                    Booking.status != BookingStatus.CANCELLED
                )
            )
            or 0
        )
        return {
            "users": await count(select(func.count()).select_from(User)),
            "trips": await count(select(func.count()).select_from(Trip)),
            "trips_last_7d": await count(
                select(func.count())
                .select_from(Trip)
                .where(Trip.created_at > func.now() - func.make_interval(0, 0, 0, 7))
            ),
            "checkins": await count(select(func.count()).select_from(CheckIn)),
            "bookings": await count(select(func.count()).select_from(Booking)),
            "total_revenue_pkr": total_revenue_pkr,
            "total_commission_pkr": total_commission_pkr,
            "places_by_status": places_by_status,
            "candidates_by_status": candidates_by_status,
            "active_alerts": await count(
                select(func.count())
                .select_from(HazardAlert)
                .where((HazardAlert.valid_to.is_(None)) | (HazardAlert.valid_to > func.now()))
            ),
        }

    async def dashboard_analytics(self, region_id: uuid.UUID | None = None) -> dict:
        """Full analytics payload for the Next.js Admin Dashboard."""
        from app.modules.bookings.models import Booking
        from app.modules.bookings.service import BookingService
        from app.modules.hazards.models import HazardAlert
        from app.modules.places.models import Place
        from app.modules.trips.models import Trip
        from app.modules.users.models import User

        now = datetime.now(UTC)
        thirty_days_ago = now - timedelta(days=30)

        place_stmt = select(func.count()).select_from(Place)
        verified_stmt = (
            select(func.count())
            .select_from(Place)
            .where(Place.verification_status == VerificationStatus.VERIFIED)
        )
        trip_stmt = select(func.count()).select_from(Trip)
        booking_stmt = select(func.coalesce(func.sum(Booking.total_pkr), 0)).where(
            Booking.status != BookingStatus.CANCELLED
        )
        if region_id:
            place_stmt = place_stmt.where(Place.region_id == region_id)
            verified_stmt = verified_stmt.where(Place.region_id == region_id)
            trip_stmt = trip_stmt.where(Trip.region_id == region_id)
            booking_stmt = booking_stmt.where(Booking.region_id == region_id)

        total_places = int(await self.s.scalar(place_stmt) or 0)
        verified_places = int(await self.s.scalar(verified_stmt) or 0)
        total_trips = int(await self.s.scalar(trip_stmt) or 0)
        total_revenue_pkr = int(await self.s.scalar(booking_stmt) or 0)
        new_users_30d = int(
            await self.s.scalar(
                select(func.count()).select_from(User).where(User.created_at >= thirty_days_ago)
            )
            or 0
        )
        active_hazards = int(
            await self.s.scalar(
                select(func.count())
                .select_from(HazardAlert)
                .where((HazardAlert.valid_to.is_(None)) | (HazardAlert.valid_to > func.now()))
            )
            or 0
        )

        # Daily trip counts for last 30 days
        day_col = func.date_trunc("day", Trip.created_at).label("day")
        daily_q = select(day_col, func.count().label("cnt")).where(Trip.created_at >= thirty_days_ago)
        if region_id:
            daily_q = daily_q.where(Trip.region_id == region_id)
        daily_rows = (await self.s.execute(daily_q.group_by(day_col).order_by(day_col))).all()
        by_date = {r.day.date().isoformat(): int(r.cnt) for r in daily_rows}

        daily_series = []
        for offset in range(29, -1, -1):
            d = (now - timedelta(days=offset)).date().isoformat()
            daily_series.append({"date": d, "trips": by_date.get(d, 0)})

        verified_pct = round((verified_places / total_places) * 100) if total_places else 0
        recent_bookings = await BookingService(self.s).list_all_bookings(limit=20)

        return {
            "total_places": total_places,
            "verified_places": verified_places,
            "verified_pct": verified_pct,
            "total_trips": total_trips,
            "total_revenue_pkr": total_revenue_pkr,
            "new_users_30d": new_users_30d,
            "active_hazards": active_hazards,
            "daily_series": daily_series,
            "recent_bookings": [b.model_dump(mode="json") for b in recent_bookings],
        }
