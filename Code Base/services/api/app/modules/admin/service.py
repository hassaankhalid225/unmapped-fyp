from __future__ import annotations

import uuid

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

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
        return {
            "users": await count(select(func.count()).select_from(User)),
            "trips": await count(select(func.count()).select_from(Trip)),
            "trips_last_7d": await count(
                select(func.count())
                .select_from(Trip)
                .where(Trip.created_at > func.now() - func.make_interval(0, 0, 0, 7))
            ),
            "checkins": await count(select(func.count()).select_from(CheckIn)),
            "places_by_status": places_by_status,
            "candidates_by_status": candidates_by_status,
            "active_alerts": await count(
                select(func.count())
                .select_from(HazardAlert)
                .where((HazardAlert.valid_to.is_(None)) | (HazardAlert.valid_to > func.now()))
            ),
        }
