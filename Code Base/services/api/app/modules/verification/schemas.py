from __future__ import annotations

import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.core.enums import CandidateStatus, PlaceCategory, SafetyTier


class CheckInIn(BaseModel):
    lat: float
    lng: float
    photo_url: str | None = None


class CheckInOut(BaseModel):
    id: uuid.UUID
    place_id: uuid.UUID
    distance_m: float
    created_at: datetime | None = None


class ReviewIn(BaseModel):
    rating: int = Field(ge=1, le=5)
    body: str | None = Field(default=None, max_length=2000)


class ReviewOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    place_id: uuid.UUID
    rating: int
    body: str | None
    created_at: datetime | None = None


class SubmissionIn(BaseModel):
    region_id: uuid.UUID
    name: str = Field(min_length=2, max_length=160)
    lat: float = Field(ge=23, le=37.5)
    lng: float = Field(ge=60, le=78)
    description: str | None = Field(default=None, max_length=2000)
    photo_url: str | None = None


class CandidateOut(BaseModel):
    id: uuid.UUID
    region_id: uuid.UUID | None
    name: str
    description: str | None
    lat: float | None
    lng: float | None
    uncertainty_m: int | None
    mention_count: int
    distinct_authors: int
    credibility: float | None
    ml_scores: dict
    evidence: list
    status: CandidateStatus
    created_at: datetime | None


class ApproveIn(BaseModel):
    name: str | None = None
    lat: float | None = None
    lng: float | None = None
    category: PlaceCategory
    safety_tier: SafetyTier = SafetyTier.B
    best_months: list[int] = Field(default_factory=list)
    access_difficulty: int = Field(default=2, ge=1, le=5)
    visit_duration_min: int = Field(default=45, ge=5, le=600)
    is_hidden: bool = True


class RejectIn(BaseModel):
    reason: str = Field(min_length=3, max_length=500)


class MergeIn(BaseModel):
    place_id: uuid.UUID
