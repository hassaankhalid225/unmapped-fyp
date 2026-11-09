from __future__ import annotations

import uuid
from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field

from app.core.enums import HazardSeverity, HazardSource, HazardType


class HazardIn(BaseModel):
    type: HazardType
    severity: HazardSeverity
    title: str = Field(min_length=3, max_length=160)
    description: str | None = None
    geometry: dict[str, Any] = Field(description="GeoJSON geometry (Point, LineString, Polygon)")
    valid_from: datetime | None = None
    valid_to: datetime | None = None
    source: HazardSource = HazardSource.ADMIN
    source_url: str | None = None


class HazardOut(BaseModel):
    id: uuid.UUID
    type: HazardType
    severity: HazardSeverity
    title: str
    description: str | None
    geometry: dict[str, Any]
    valid_from: datetime | None
    valid_to: datetime | None
    source: HazardSource
