from __future__ import annotations

import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.trips.models import ItineraryVersion, Trip


class TripRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.s = session

    async def add(self, trip: Trip) -> Trip:
        self.s.add(trip)
        await self.s.flush()
        return trip

    async def get_owned(self, trip_id: uuid.UUID, user_id: uuid.UUID) -> Trip | None:
        return await self.s.scalar(select(Trip).where(Trip.id == trip_id, Trip.user_id == user_id))

    async def list_for_user(self, user_id: uuid.UUID, limit: int, after_id: uuid.UUID | None) -> list[Trip]:
        stmt = select(Trip).where(Trip.user_id == user_id)
        if after_id:
            stmt = stmt.where(Trip.id < after_id)
        stmt = stmt.order_by(Trip.id.desc()).limit(limit + 1)
        return list((await self.s.scalars(stmt)).all())

    async def get_version(self, trip_id: uuid.UUID, version_no: int) -> ItineraryVersion | None:
        return await self.s.scalar(
            select(ItineraryVersion).where(
                ItineraryVersion.trip_id == trip_id, ItineraryVersion.version_no == version_no
            )
        )

    async def list_versions(self, trip_id: uuid.UUID) -> list[ItineraryVersion]:
        return list(
            (
                await self.s.scalars(
                    select(ItineraryVersion)
                    .where(ItineraryVersion.trip_id == trip_id)
                    .order_by(ItineraryVersion.version_no)
                )
            ).all()
        )

    async def add_version(self, version: ItineraryVersion) -> ItineraryVersion:
        self.s.add(version)
        await self.s.flush()
        return version

    async def delete(self, trip: Trip) -> None:
        await self.s.delete(trip)
