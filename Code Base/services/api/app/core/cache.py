"""Thin async Redis JSON cache. Falls back to a no-op if Redis is unavailable."""

from __future__ import annotations

import json
from typing import Any

import redis.asyncio as redis

from app.core.config import settings
from app.core.logging import logger

_client: redis.Redis | None = None


def get_redis() -> redis.Redis:
    global _client
    if _client is None:
        _client = redis.from_url(settings.redis_url, decode_responses=True)
    return _client


async def cache_get(key: str) -> Any | None:
    try:
        raw = await get_redis().get(key)
    except Exception as e:  # cache must never break a request
        logger.warning("cache_get_failed", key=key, error=str(e))
        return None
    return json.loads(raw) if raw else None


async def cache_set(key: str, value: Any, ttl_s: int) -> None:
    try:
        await get_redis().set(key, json.dumps(value), ex=ttl_s)
    except Exception as e:
        logger.warning("cache_set_failed", key=key, error=str(e))
