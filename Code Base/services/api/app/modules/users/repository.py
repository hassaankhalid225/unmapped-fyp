from __future__ import annotations

import uuid
from datetime import UTC, datetime

from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.users.models import RefreshToken, User, UserPreferences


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
