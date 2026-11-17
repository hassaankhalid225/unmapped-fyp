from __future__ import annotations

import uuid
from datetime import UTC, datetime

from sqlalchemy import delete, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.users.models import PasswordResetToken, RefreshToken, SavedPlace, User, UserPreferences


class UserRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.s = session

    async def get(self, user_id: uuid.UUID) -> User | None:
        return await self.s.get(User, user_id)

    async def get_by_email(self, email: str) -> User | None:
        return await self.s.scalar(select(User).where(User.email == email))

    async def get_by_google_sub(self, sub: str) -> User | None:
        return await self.s.scalar(select(User).where(User.google_sub == sub))

    async def add(self, user: User) -> User:
        self.s.add(user)
        if user.preferences is None:
            user.preferences = UserPreferences()
        await self.s.flush()
        return user

    async def delete(self, user: User) -> None:
        await self.s.delete(user)

    # --- refresh tokens
    async def add_refresh(self, token: RefreshToken) -> None:
        self.s.add(token)
        await self.s.flush()

    async def get_refresh(self, token_hash: str) -> RefreshToken | None:
        return await self.s.scalar(select(RefreshToken).where(RefreshToken.token_hash == token_hash))

    async def revoke_refresh(self, token_hash: str) -> None:
        await self.s.execute(
            update(RefreshToken)
            .where(RefreshToken.token_hash == token_hash, RefreshToken.revoked_at.is_(None))
            .values(revoked_at=datetime.now(UTC))
        )

    async def revoke_all_refresh(self, user_id: uuid.UUID) -> None:
        await self.s.execute(
            update(RefreshToken)
            .where(RefreshToken.user_id == user_id, RefreshToken.revoked_at.is_(None))
            .values(revoked_at=datetime.now(UTC))
        )

    # --- password reset tokens
    async def add_password_reset(self, token: PasswordResetToken) -> None:
        self.s.add(token)
        await self.s.flush()

    async def get_password_reset(self, token_hash: str) -> PasswordResetToken | None:
        return await self.s.scalar(
            select(PasswordResetToken).where(PasswordResetToken.token_hash == token_hash)
        )

    # --- saved places (wishlist)
    async def list_saved_place_ids(self, user_id: uuid.UUID) -> list[uuid.UUID]:
        rows = (
            await self.s.execute(
                select(SavedPlace.place_id)
                .where(SavedPlace.user_id == user_id)
                .order_by(SavedPlace.created_at.desc())
            )
        ).scalars()
        return list(rows)

    async def save_place(self, user_id: uuid.UUID, place_id: uuid.UUID) -> SavedPlace:
        existing = await self.s.scalar(
            select(SavedPlace).where(SavedPlace.user_id == user_id, SavedPlace.place_id == place_id)
        )
        if existing:
            return existing
        sp = SavedPlace(user_id=user_id, place_id=place_id)
        self.s.add(sp)
        await self.s.flush()
        return sp

    async def unsave_place(self, user_id: uuid.UUID, place_id: uuid.UUID) -> None:
        await self.s.execute(
            delete(SavedPlace).where(SavedPlace.user_id == user_id, SavedPlace.place_id == place_id)
        )
