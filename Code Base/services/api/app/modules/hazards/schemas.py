from __future__ import annotations

import uuid
from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field, field_validator, model_validator

from app.core.enums import HazardSeverity, HazardSource, HazardType
from app.core.validation import SafeUrl

GEOJSON_TYPES = {"Point", "MultiPoint", "LineString", "MultiLineString", "Polygon", "MultiPolygon"}
MAX_GEOJSON_POINTS = 5000


def _positions(coords: Any) -> list[list[float]]:
    """Flatten nested GeoJSON coordinates to [lng, lat] positions."""
    if isinstance(coords, list) and coords and all(isinstance(c, int | float) for c in coords):
        return [coords]
    if isinstance(coords, list):
        out: list[list[float]] = []
        for c in coords:
            out.extend(_positions(c))
        return out
    raise ValueError("coordinates must be nested arrays of numbers")


def validate_geojson(g: dict[str, Any]) -> dict[str, Any]:
    if g.get("type") not in GEOJSON_TYPES:
        raise ValueError(f"geometry.type must be one of {sorted(GEOJSON_TYPES)}")
    pts = _positions(g.get("coordinates"))
    if not pts:
        raise ValueError("geometry.coordinates must not be empty")
    if len(pts) > MAX_GEOJSON_POINTS:
        raise ValueError(f"geometry has more than {MAX_GEOJSON_POINTS} positions")
    for p in pts:
        if len(p) < 2 or not (-180 <= p[0] <= 180 and -90 <= p[1] <= 90):
            raise ValueError("each position must be [lng, lat] within valid ranges")
    return {"type": g["type"], "coordinates": g["coordinates"]}


class HazardIn(BaseModel):
    type: HazardType
    severity: HazardSeverity
    title: str = Field(min_length=3, max_length=160)
    description: str | None = Field(default=None, max_length=5000)
    geometry: dict[str, Any] = Field(description="GeoJSON geometry (Point, LineString, Polygon)")
    valid_from: datetime | None = None
    valid_to: datetime | None = None
    source: HazardSource = HazardSource.ADMIN
    source_url: SafeUrl | None = None

    @field_validator("geometry")
    @classmethod
    def _geometry(cls, v: dict[str, Any]) -> dict[str, Any]:
        return validate_geojson(v)

    @model_validator(mode="after")
    def _window(self) -> HazardIn:
        if self.valid_from and self.valid_to and self.valid_to <= self.valid_from:
            raise ValueError("valid_to must be after valid_from")
        return self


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


class TextClassifyIn(BaseModel):
    text: str = Field(min_length=3, max_length=1000)


class RoadStatusOut(BaseModel):
    corridor: str | None
    status: str
    hazard_type: str
    severity: str
    confidence: float
    recommended_action: str
    explanation: str


class ReplayBenchmarkOut(BaseModel):
    nlp_accuracy: float
    nlp_macro_f1: float
    hazard_unaware: dict[str, Any]
    blanket_ban: dict[str, Any]
    unmapped_ai: dict[str, Any]
    summary_verdict: str
