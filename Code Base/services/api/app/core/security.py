"""Password hashing, JWT and token helpers."""

from __future__ import annotations

import hashlib
import hmac
import secrets
from datetime import UTC, datetime, timedelta
from typing import Any

import jwt
from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerifyMismatchError

from app.core.config import settings
from app.core.constants import PUBLIC_AUTHOR_HASH_LEN
from app.core.errors import UnauthorizedError

_hasher = PasswordHasher()


def hash_password(password: str) -> str:
    return _hasher.hash(password)


def verify_password(password: str, password_hash: str) -> bool:
    try:
        return _hasher.verify(password_hash, password)
    except (VerifyMismatchError, InvalidHashError):
        return False


def create_access_token(subject: str, role: str, extra: dict[str, Any] | None = None) -> str:
    now = datetime.now(UTC)
    payload = {
        "sub": subject,
        "role": role,
        "type": "access",
        "iat": now,
        "exp": now + timedelta(minutes=settings.access_token_ttl_min),
        **(extra or {}),
    }
    return jwt.encode(payload, settings.jwt_secret, algorithm=settings.jwt_algorithm)


def decode_access_token(token: str) -> dict[str, Any]:
    try:
        payload = jwt.decode(token, settings.jwt_secret, algorithms=[settings.jwt_algorithm])
    except jwt.ExpiredSignatureError as e:
        raise UnauthorizedError("Token expired", code="token_expired") from e
    except jwt.PyJWTError as e:
        raise UnauthorizedError("Invalid token", code="invalid_token") from e
    if payload.get("type") != "access":
        raise UnauthorizedError("Invalid token type", code="invalid_token")
    return payload


def new_refresh_token() -> str:
    return secrets.token_urlsafe(48)


def hash_token(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


def hash_author_handle(handle: str) -> str:
    """Salted HMAC for social-media author handles (never stored raw)."""
    return hmac.new(settings.hash_salt.encode(), handle.lower().encode(), hashlib.sha256).hexdigest()


def public_author_id(user_id: str) -> str:
    """Stable, non-reversible id for showing who wrote public content (never the raw user id)."""
    digest = hmac.new(settings.hash_salt.encode(), f"author:{user_id}".encode(), hashlib.sha256)
    return digest.hexdigest()[:PUBLIC_AUTHOR_HASH_LEN]
