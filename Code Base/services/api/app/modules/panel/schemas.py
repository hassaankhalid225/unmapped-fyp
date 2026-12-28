from __future__ import annotations

import json
import uuid
from datetime import datetime
from typing import Annotated, Any

from pydantic import AfterValidator, BaseModel, Field, model_validator

from app.core.enums import PlaceCategory, SafetyTier, UserRole, VerificationStatus
from app.core.validation import MonthList, PkLat, PkLng, SafeUrl
from app.modules.hazards.schemas import HazardIn

MAX_RECORD_BYTES = 32_000


def _small(v: dict[str, Any]) -> dict[str, Any]:
    if len(json.dumps(v)) > MAX_RECORD_BYTES:
        raise ValueError(f"record is larger than {MAX_RECORD_BYTES} bytes")
    return v


RecordData = Annotated[dict[str, Any], AfterValidator(_small)]


class PanelPlacePatch(BaseModel):
    """Only the fields that are sent are changed. `extras` is merged into the panel-only details."""

    name: str | None = Field(default=None, min_length=2, max_length=160)
    description: str | None = Field(default=None, max_length=5000)
    lat: PkLat | None = None
    lng: PkLng | None = None
    category: PlaceCategory | None = None
    safety_tier: SafetyTier | None = None
    access_difficulty: int | None = Field(default=None, ge=1, le=5)
    best_months: MonthList | None = None
    visit_duration_min: int | None = Field(default=None, ge=5, le=1440)
    entry_fee_pkr: int | None = Field(default=None, ge=0, le=1_000_000)
    verification_status: VerificationStatus | None = None
    photo_url: SafeUrl | None = None
    extras: RecordData = Field(default_factory=dict)

    @model_validator(mode="after")
    def _both_coordinates(self) -> PanelPlacePatch:
        if (self.lat is None) != (self.lng is None):
            raise ValueError("lat and lng must be sent together")
        return self


class PanelPlaceCreate(PanelPlacePatch):
    id: uuid.UUID | None = None  # chosen by the panel, so it can show the row at once
    name: str = Field(min_length=2, max_length=160)
    lat: PkLat
    lng: PkLng
    category: PlaceCategory
    is_hidden: bool = False


class PanelHazardCreate(BaseModel):
    id: uuid.UUID | None = None
    hazard: HazardIn
    extras: RecordData = Field(default_factory=dict)


class PanelHazardPatch(BaseModel):
    active: bool
    valid_to: datetime | None = None
    extras: RecordData = Field(default_factory=dict)


class PanelReviewPatch(BaseModel):
    hidden: bool
    extras: RecordData = Field(default_factory=dict)


class StaffIn(BaseModel):
    email: str = Field(min_length=3, max_length=254)
    role: UserRole


class RecordIn(BaseModel):
    data: RecordData
