"""Rate limiting (slowapi). Limits are keyed per authenticated user, falling back to client IP.

Behind a reverse proxy, run uvicorn with `--proxy-headers` and set `FORWARDED_ALLOW_IPS` to the
proxy address so `request.client.host` is the real client IP rather than the proxy's.
"""

from __future__ import annotations

from slowapi import Limiter
from slowapi.util import get_remote_address
from starlette.requests import Request

from app.core.config import settings
from app.core.errors import AppError
from app.core.security import decode_access_token


def rate_limit_key(request: Request) -> str:
    auth = request.headers.get("authorization", "")
    if auth.lower().startswith("bearer "):
        try:
            return f"user:{decode_access_token(auth[7:].strip())['sub']}"
        except (AppError, KeyError):
            pass  # invalid token → treat as anonymous; the route itself will reject it
    return f"ip:{get_remote_address(request)}"


limiter = Limiter(
    key_func=rate_limit_key,
    default_limits=[settings.rate_limit_default],
    enabled=settings.rate_limit_enabled,
    headers_enabled=False,
    storage_uri=None if settings.environment in {"local", "test"} else settings.redis_url,
)
