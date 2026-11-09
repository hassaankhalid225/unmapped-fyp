from __future__ import annotations

from datetime import UTC, datetime, timedelta

from app.core.config import settings
from app.core.errors import ConflictError, UnauthorizedError
from app.core.security import (
    create_access_token,
    hash_password,
    hash_token,
    new_refresh_token,
    verify_password,
)
from app.modules.auth.schemas import LoginIn, RegisterIn, TokenPair
from app.modules.users.models import RefreshToken, User
from app.modules.users.repository import UserRepository


class AuthService:
    def __init__(self, users: UserRepository) -> None:
        self.users = users

    async def _issue(self, user: User, user_agent: str | None = None) -> TokenPair:
        raw = new_refresh_token()
        await self.users.add_refresh(
            RefreshToken(
                user_id=user.id,
                token_hash=hash_token(raw),
                expires_at=datetime.now(UTC) + timedelta(days=settings.refresh_token_ttl_days),
                user_agent=(user_agent or "")[:255],
            )
        )
        return TokenPair(
            access_token=create_access_token(str(user.id), user.role.value),
            refresh_token=raw,
            expires_in=settings.access_token_ttl_min * 60,
        )

    async def register(self, data: RegisterIn, user_agent: str | None = None) -> TokenPair:
        if await self.users.get_by_email(data.email):
            raise ConflictError("Email already registered", code="email_taken")
        user = await self.users.add(
            User(email=data.email, full_name=data.full_name, password_hash=hash_password(data.password))
        )
        return await self._issue(user, user_agent)

    async def login(self, data: LoginIn, user_agent: str | None = None) -> TokenPair:
        user = await self.users.get_by_email(data.email)
        if not user or not user.password_hash or not verify_password(data.password, user.password_hash):
            raise UnauthorizedError("Invalid email or password", code="invalid_credentials")
        if not user.is_active:
            raise UnauthorizedError("Account disabled", code="inactive_user")
        return await self._issue(user, user_agent)

    async def google(self, id_token_str: str, user_agent: str | None = None) -> TokenPair:
        from google.auth.transport import requests as g_requests
        from google.oauth2 import id_token

        try:
            info = id_token.verify_oauth2_token(id_token_str, g_requests.Request())
        except ValueError as e:
            raise UnauthorizedError("Invalid Google token", code="invalid_google_token") from e
        if settings.google_client_ids and info.get("aud") not in settings.google_client_ids:
            raise UnauthorizedError("Google token audience mismatch", code="invalid_google_token")

        user = await self.users.get_by_google_sub(info["sub"]) or await self.users.get_by_email(info["email"])
        if user is None:
            user = await self.users.add(
                User(
                    email=info["email"],
                    full_name=info.get("name") or info["email"].split("@")[0],
                    google_sub=info["sub"],
                    avatar_url=info.get("picture"),
                )
            )
        elif not user.google_sub:
            user.google_sub = info["sub"]
        return await self._issue(user, user_agent)

    async def refresh(self, raw: str, user_agent: str | None = None) -> TokenPair:
        token = await self.users.get_refresh(hash_token(raw))
        now = datetime.now(UTC)
        if token is None or token.revoked_at is not None or token.expires_at < now:
            raise UnauthorizedError("Invalid refresh token", code="invalid_refresh")
        await self.users.revoke_refresh(token.token_hash)  # rotation
        user = await self.users.get(token.user_id)
        if user is None or not user.is_active:
            raise UnauthorizedError("User inactive", code="inactive_user")
        return await self._issue(user, user_agent)

    async def logout(self, raw: str) -> None:
        await self.users.revoke_refresh(hash_token(raw))
