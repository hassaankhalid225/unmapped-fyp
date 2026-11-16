from __future__ import annotations

import uuid
from datetime import date, datetime
from typing import Literal

from pydantic import BaseModel, Field, model_validator

from app.core.config import settings
from app.core.enums import BudgetBand, Pace, PlaceCategory, TripStatus, VehicleType
from app.modules.hazards.schemas import HazardOut
from app.modules.places.schemas import PlaceSummary


class StartPoint(BaseModel):
    lat: float = Field(ge=23, le=37.5)
    lng: float = Field(ge=60, le=78)
    label: str | None = Field(default=None, max_length=120)


class TripCreate(BaseModel):
    region_slug: str
    start: StartPoint
    start_date: date
    days: int = Field(ge=1, le=settings.max_trip_days)
    pace: Pace = Pace.NORMAL
    interests: list[PlaceCategory] = Field(default_factory=list, max_length=12)
    budget_band: BudgetBand = BudgetBand.MID
    vehicle_type: VehicleType = VehicleType.CAR
    people: int = Field(default=1, ge=1, le=30)
    title: str | None = Field(default=None, max_length=120)


class RerouteRequest(BaseModel):
    scope: Literal["trip", "day"] = "trip"
    day_index: int | None = None
    locked_place_ids: list[uuid.UUID] = Field(default_factory=list)
    excluded_place_ids: list[uuid.UUID] = Field(default_factory=list)
    stability_ratio: float = Field(default=settings.default_stability_ratio, ge=0, le=1)
    seed: int | None = None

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
