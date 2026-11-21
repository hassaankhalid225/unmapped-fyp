from __future__ import annotations

import uuid
from datetime import date, datetime
from zoneinfo import ZoneInfo

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from app.core.constants import ITINERARY_TIMEZONE
from app.core.enums import BookingStatus, BookingType, VehicleType


class GuideOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    region_id: uuid.UUID
    full_name: str
    phone: str | None = None
    bio: str | None = None
    languages: list[str]
    specialties: list[str]
    vehicle_type: VehicleType
    daily_rate_pkr: int
    rating: float
    trips_completed: int
    avatar_url: str | None = None
    is_verified: bool


class ExperienceOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    region_id: uuid.UUID
    slug: str
    title: str
    subtitle: str | None = None
    description: str | None = None
    duration_days: int
    price_pkr: int
    rating: float
    review_count: int
    category: str
    image_url: str | None = None
    inclusions: list
    highlights: list
    is_featured: bool


class BookingCreate(BaseModel):
    booking_type: BookingType
    guide_id: uuid.UUID | None = None
    experience_id: uuid.UUID | None = None
    start_date: date
    guests: int = Field(default=1, ge=1, le=20)
    days: int = Field(default=1, ge=1, le=14)
    notes: str | None = Field(default=None, max_length=500)

    @field_validator("start_date")
    @classmethod
    def _not_in_past(cls, v: date) -> date:
        # Compare in Pakistan time: a booking for "today" in Karachi must be accepted.
        today = datetime.now(ZoneInfo(ITINERARY_TIMEZONE)).date()
        if v < today:
            raise ValueError("start_date cannot be in the past")
        return v

    @model_validator(mode="after")
    def _check_target(self) -> BookingCreate:
        if self.booking_type == BookingType.GUIDE and self.guide_id is None:
            raise ValueError("guide_id is required for guide bookings")
        if self.booking_type == BookingType.EXPERIENCE and self.experience_id is None:
            raise ValueError("experience_id is required for experience bookings")
        return self


class BookingStatusPatch(BaseModel):
    status: BookingStatus


class BookingOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    booking_code: str
    user_id: uuid.UUID
    region_id: uuid.UUID
    booking_type: BookingType
    guide_id: uuid.UUID | None = None
    experience_id: uuid.UUID | None = None
    item_title: str | None = None
    customer_name: str | None = None
    start_date: date
    guests: int
    days: int
    total_pkr: int
    commission_pkr: int
    status: BookingStatus
    notes: str | None = None
    created_at: datetime
