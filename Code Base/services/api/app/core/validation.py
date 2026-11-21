"""Reusable input types and helpers (coordinates, URLs, cursors, search patterns)."""

from __future__ import annotations

import uuid
from typing import Annotated

from pydantic import AfterValidator, Field

from app.core.constants import (
    FORBIDDEN_URL_SCHEMES,
    MAX_URL_LENGTH,
    PK_LAT_MAX,
    PK_LAT_MIN,
    PK_LNG_MAX,
    PK_LNG_MIN,
)
from app.core.errors import DomainValidationError

PkLat = Annotated[float, Field(ge=PK_LAT_MIN, le=PK_LAT_MAX)]
PkLng = Annotated[float, Field(ge=PK_LNG_MIN, le=PK_LNG_MAX)]


def _safe_url(v: str) -> str:
    v = v.strip()
    if v.lower().startswith(FORBIDDEN_URL_SCHEMES):
        raise ValueError("URL scheme not allowed")
    return v


SafeUrl = Annotated[str, Field(min_length=1, max_length=MAX_URL_LENGTH), AfterValidator(_safe_url)]


def _check_months(v: list[int]) -> list[int]:
    if any(m < 1 or m > 12 for m in v):
        raise ValueError("months must be numbers 1-12")
    return sorted(set(v))


MonthList = Annotated[list[int], Field(max_length=12), AfterValidator(_check_months)]


def decode_cursor(cursor: str | None) -> uuid.UUID | None:
    """Cursors are opaque to clients; internally they are the last item's UUID."""
    if not cursor:
        return None
    try:
        return uuid.UUID(cursor)
    except ValueError as e:
        raise DomainValidationError("Invalid pagination cursor", code="bad_cursor") from e


def like_pattern(q: str) -> str:
    """Escape LIKE wildcards so user search text is matched literally (pair with a backslash escape)."""
    escaped = q.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
    return f"%{escaped}%"
