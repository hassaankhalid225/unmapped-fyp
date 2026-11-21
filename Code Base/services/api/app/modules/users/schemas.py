from __future__ import annotations

import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field

from app.core.enums import BudgetBand, Pace, PlaceCategory, UserRole, VehicleType
from app.core.validation import SafeUrl


class PreferencesIn(BaseModel):
    pace: Pace = Pace.NORMAL
    interests: list[PlaceCategory] = Field(default_factory=list, max_length=12)
    budget_band: BudgetBand = BudgetBand.MID
    vehicle_type: VehicleType = VehicleType.CAR


class PreferencesOut(PreferencesIn):
    model_config = ConfigDict(from_attributes=True)


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    email: EmailStr
    full_name: str
    avatar_url: str | None = None
    home_city: str | None = None
    role: UserRole
    preferences: PreferencesOut | None = None


class UserUpdate(BaseModel):
    full_name: str | None = Field(default=None, min_length=2, max_length=120)
    avatar_url: SafeUrl | None = None
    home_city: str | None = Field(default=None, max_length=80)


class SavePlaceIn(BaseModel):
    place_id: uuid.UUID


class VisitedCheckInOut(BaseModel):
    id: uuid.UUID
    place_id: uuid.UUID
    place_name: str
    category: PlaceCategory
    is_hidden: bool
    checked_in_at: datetime


class PassportOut(BaseModel):
    total_visits: int
    hidden_spots_discovered: int
    explorer_tier: str
    visits: list[VisitedCheckInOut]
