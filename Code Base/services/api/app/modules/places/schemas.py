from __future__ import annotations

import uuid
from typing import Generic, TypeVar

from pydantic import BaseModel, ConfigDict, Field

from app.core.enums import PlaceCategory, SafetyTier, VerificationStatus
from app.core.validation import MonthList, PkLat, PkLng


class PhotoOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    url: str
    attribution: str | None = None


class PlaceSummary(BaseModel):
    id: uuid.UUID
    name: str
    name_ur: str | None = None
    category: PlaceCategory
    lat: float
    lng: float
    is_hidden: bool
    credibility: float
    safety_tier: SafetyTier
    thumbnail: str | None = None


class PlaceDetail(PlaceSummary):
    description: str | None = None
    access_difficulty: int
    best_months: list[int]
    visit_duration_min: int
    opening_hours: dict | None = None
    entry_fee_pkr: int
    photos: list[PhotoOut] = Field(default_factory=list)
    rating_avg: float | None = None
    rating_count: int = 0
    verification_status: VerificationStatus


class PlaceUpsert(BaseModel):
    region_id: uuid.UUID
    name: str = Field(min_length=2, max_length=160)
    name_ur: str | None = Field(default=None, max_length=160)
    category: PlaceCategory
    description: str | None = Field(default=None, max_length=5000)
    lat: PkLat
    lng: PkLng
    is_hidden: bool = False
    safety_tier: SafetyTier = SafetyTier.B
    access_difficulty: int = Field(default=1, ge=1, le=5)
    best_months: MonthList = Field(default_factory=list)
    visit_duration_min: int = Field(default=45, ge=5, le=600)
    opening_hours: dict | None = None
    entry_fee_pkr: int = Field(default=0, ge=0, le=1_000_000)
    verification_status: VerificationStatus = VerificationStatus.VERIFIED


T = TypeVar("T")


class Page(BaseModel, Generic[T]):
    items: list[T]
    next_cursor: str | None = None
