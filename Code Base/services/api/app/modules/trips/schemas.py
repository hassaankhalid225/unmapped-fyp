from __future__ import annotations

import uuid
from datetime import date, datetime, timedelta
from typing import Literal
from zoneinfo import ZoneInfo

from pydantic import BaseModel, Field, field_validator, model_validator

from app.core.config import settings
from app.core.constants import ITINERARY_TIMEZONE, MAX_TRIP_LEAD_DAYS
from app.core.enums import BudgetBand, Pace, PlaceCategory, TripStatus, VehicleType
from app.core.validation import PkLat, PkLng
from app.modules.hazards.schemas import HazardOut
from app.modules.places.schemas import PlaceSummary


class StartPoint(BaseModel):
    lat: PkLat
    lng: PkLng
    label: str | None = Field(default=None, max_length=120)


class TripCreate(BaseModel):
    region_slug: str = Field(min_length=1, max_length=64)
    start: StartPoint
    start_date: date
    days: int = Field(ge=1, le=settings.max_trip_days)
    pace: Pace = Pace.NORMAL
    interests: list[PlaceCategory] = Field(default_factory=list, max_length=12)
    budget_band: BudgetBand = BudgetBand.MID
    vehicle_type: VehicleType = VehicleType.CAR
    people: int = Field(default=1, ge=1, le=30)
    title: str | None = Field(default=None, max_length=120)
    # Same input + same seed => same itinerary (FR-TRIP-09). Omit for a fresh random plan.
    seed: int | None = Field(default=None, ge=0, le=2**31 - 1)

    @field_validator("start_date")
    @classmethod
    def _sane_start_date(cls, v: date) -> date:
        today = datetime.now(ZoneInfo(ITINERARY_TIMEZONE)).date()
        if v < today - timedelta(days=1):
            raise ValueError("start_date cannot be in the past")
        if v > today + timedelta(days=MAX_TRIP_LEAD_DAYS):
            raise ValueError(f"start_date must be within {MAX_TRIP_LEAD_DAYS} days")
        return v


class RerouteRequest(BaseModel):
    scope: Literal["trip", "day"] = "trip"
    day_index: int | None = Field(default=None, ge=0)
    locked_place_ids: list[uuid.UUID] = Field(default_factory=list, max_length=50)
    excluded_place_ids: list[uuid.UUID] = Field(default_factory=list, max_length=100)
    stability_ratio: float = Field(default=settings.default_stability_ratio, ge=0, le=1)
    seed: int | None = Field(default=None, ge=0, le=2**31 - 1)

    @model_validator(mode="after")
    def day_needed(self) -> RerouteRequest:
        if self.scope == "day" and self.day_index is None:
            raise ValueError("day_index is required when scope='day'")
        return self


class TripUpdate(BaseModel):
    title: str = Field(min_length=1, max_length=120)


class WeatherDay(BaseModel):
    date: str
    code: int
    summary: str
    t_max: float | None = None
    t_min: float | None = None
    precip_mm: float | None = None
    sunrise: str | None = None
    sunset: str | None = None


class StopOut(BaseModel):
    place: PlaceSummary
    arrive_at: datetime
    depart_at: datetime
    travel_seconds: int
    travel_meters: int
    locked: bool


class DayOut(BaseModel):
    day_index: int
    date: date
    weather: WeatherDay | None = None
    stops: list[StopOut]
    route_polyline: list[list[float]] = Field(default_factory=list)


class BudgetOut(BaseModel):
    fuel: int
    entry: int
    food: int
    stay: int
    total: int


class TripSummary(BaseModel):
    total_travel_km: float
    total_travel_min: int
    hidden_spots: int
    stops: int
    budget_pkr: BudgetOut
    warnings: list[str] = Field(default_factory=list)


class TripListItem(BaseModel):
    id: uuid.UUID
    title: str
    region_id: uuid.UUID
    start_date: date
    days: int
    status: TripStatus
    version: int
    created_at: datetime | None = None


class TripDetail(BaseModel):
    id: uuid.UUID
    title: str
    region_id: uuid.UUID
    start_label: str | None
    start_date: date
    days: int
    status: TripStatus
    version: int
    preferences: dict
    summary: TripSummary
    itinerary: list[DayOut]
    alerts: list[HazardOut] = Field(default_factory=list)
    # True when an active danger alert now blocks a planned stop: the app should offer a re-route.
    reroute_suggested: bool = False


class VersionOut(BaseModel):
    version_no: int
    created_at: datetime | None
    summary: dict
    params: dict


class OfflineBundle(BaseModel):
    trip: TripDetail
    tile_bbox: tuple[float, float, float, float]
    tile_zoom: tuple[int, int]
    emergency_contacts: list[dict[str, str]]
    generated_at: datetime


# --- Trip readiness (go / no-go + packing list). Built by app/modules/trips/readiness.py.
class ReadinessReasonOut(BaseModel):
    level: Literal["info", "caution", "no_go"]
    code: str
    message: str


class PackItemOut(BaseModel):
    key: str
    label: str
    why: str | None = None
    qty: int | None = None
    essential: bool = False


class PackSectionOut(BaseModel):
    key: str
    title: str
    items: list[PackItemOut]


class ReadinessOut(BaseModel):
    trip_id: uuid.UUID
    verdict: Literal["go", "caution", "no_go"]
    headline: str
    reasons: list[ReadinessReasonOut]
    packing: list[PackSectionOut]
    safety_tips: list[str]
    min_temp_c: float | None = None
    snow_expected: bool = False
    forecast_available: bool = False
    generated_at: datetime
