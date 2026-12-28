from __future__ import annotations

import uuid

from sqlalchemy import Row, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.users.models import User
from app.modules.verification.models import CheckIn, Review


class VerificationRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.s = session

    async def list_reviews(self, place_id: uuid.UUID, limit: int, before_id: uuid.UUID | None) -> list[Row]:
        """Newest first (UUIDv7 ids are time-ordered). Returns limit+1 rows so callers can page."""
        stmt = (
            select(Review, User.full_name)
            .outerjoin(User, User.id == Review.user_id)
            .where(Review.place_id == place_id, ~Review.is_hidden)
        )
        if before_id is not None:
            stmt = stmt.where(Review.id < before_id)
        stmt = stmt.order_by(Review.id.desc()).limit(limit + 1)
        return list((await self.s.execute(stmt)).all())

    async def get_checkin_by_key(self, user_id: uuid.UUID, key: str) -> CheckIn | None:
        return await self.s.scalar(
            select(CheckIn).where(CheckIn.user_id == user_id, CheckIn.idempotency_key == key)
        )
