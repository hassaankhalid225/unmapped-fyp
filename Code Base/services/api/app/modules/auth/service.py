from __future__ import annotations

import secrets
from datetime import UTC, datetime, timedelta

from app.core.config import settings
from app.core.errors import ConflictError, DomainValidationError, UnauthorizedError
from app.core.security import (
    create_access_token,
    hash_password,
    hash_token,
    new_refresh_token,
    verify_password,
)
from app.integrations.mailer import send_email
from app.modules.auth.schemas import ForgotPasswordOut, LoginIn, RegisterIn, TokenPair
from app.modules.users.models import PasswordResetToken, RefreshToken, User
from app.modules.users.repository import UserRepository

# Verified against when the email is unknown so login timing does not reveal registered emails.
_DUMMY_PASSWORD_HASH = hash_password("timing-equaliser-not-a-real-password-1")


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
        if not user or not user.password_hash:
            verify_password(data.password, _DUMMY_PASSWORD_HASH)
            raise UnauthorizedError("Invalid email or password", code="invalid_credentials")
        if not verify_password(data.password, user.password_hash):
            raise UnauthorizedError("Invalid email or password", code="invalid_credentials")
        if not user.is_active:
            raise UnauthorizedError("Account disabled", code="inactive_user")
        return await self._issue(user, user_agent)

    async def google(self, id_token_str: str, user_agent: str | None = None) -> TokenPair:
        from google.auth.exceptions import GoogleAuthError
        from google.auth.transport import requests as g_requests
        from google.oauth2 import id_token
        from starlette.concurrency import run_in_threadpool

        try:
            # Blocking: fetches Google's signing certs over HTTP, so keep it off the event loop.
            info = await run_in_threadpool(id_token.verify_oauth2_token, id_token_str, g_requests.Request())
        except (ValueError, GoogleAuthError) as e:
            raise UnauthorizedError("Invalid Google token", code="invalid_google_token") from e
        if not info.get("email") or info.get("email_verified") is False:
            raise UnauthorizedError("Google account has no verified email", code="invalid_google_token")

        accepted_ids = settings.effective_google_client_ids
        if accepted_ids and info.get("aud") not in accepted_ids:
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
        if not user.is_active:
            raise UnauthorizedError("Account disabled", code="inactive_user")
        return await self._issue(user, user_agent)

    async def refresh(self, raw: str, user_agent: str | None = None) -> TokenPair:
        token = await self.users.get_refresh(hash_token(raw))
        now = datetime.now(UTC)
        if token is not None and token.revoked_at is not None:
            # Reuse of a rotated token means it leaked: end every session of that user.
            await self.users.revoke_all_refresh(token.user_id)
            await self.users.s.commit()  # persist before the error triggers the session rollback
            raise UnauthorizedError("Invalid refresh token", code="invalid_refresh")
        if token is None or token.expires_at < now:
            raise UnauthorizedError("Invalid refresh token", code="invalid_refresh")
        await self.users.revoke_refresh(token.token_hash)  # rotation
        user = await self.users.get(token.user_id)
        if user is None or not user.is_active:
            raise UnauthorizedError("User inactive", code="inactive_user")
        return await self._issue(user, user_agent)

    async def logout(self, raw: str) -> None:
        await self.users.revoke_refresh(hash_token(raw))

    async def forgot_password(self, email: str) -> ForgotPasswordOut:
        user = await self.users.get_by_email(email)
        if user is None or not user.is_active:
            # Always return 200 to prevent account enumeration
            return ForgotPasswordOut()

        raw_code = f"{secrets.randbelow(900000) + 100000}"  # 6-digit reset code
        await self.users.add_password_reset(
            PasswordResetToken(
                user_id=user.id,
                token_hash=hash_token(raw_code),
                expires_at=datetime.now(UTC) + timedelta(minutes=settings.password_reset_ttl_min),
            )
        )
        sent = await send_email(
            to_email=user.email,
            subject="Unmapped — Password Reset Code",
            body=(
                f"Salam {user.full_name},\n\n"
                f"Your Unmapped password reset code is: {raw_code}\n"
                f"This code expires in {settings.password_reset_ttl_min} minutes.\n\n"
                "If you did not request this, you can safely ignore this email."
            ),
        )
        dev_token = raw_code if (not sent and settings.environment in {"local", "test"}) else None
        return ForgotPasswordOut(dev_token=dev_token)

    async def reset_password(self, raw_token: str, new_password: str) -> None:
        token = await self.users.get_password_reset(hash_token(raw_token.strip()))
        now = datetime.now(UTC)
        if token is None or token.used_at is not None or token.expires_at < now:
            raise DomainValidationError("Invalid or expired reset code", code="invalid_reset_token")
        user = await self.users.get(token.user_id)
        if user is None or not user.is_active:
            raise DomainValidationError("User account not available", code="inactive_user")

        user.password_hash = hash_password(new_password)
        token.used_at = now
        await self.users.revoke_all_refresh(user.id)
        await self.users.s.flush()
