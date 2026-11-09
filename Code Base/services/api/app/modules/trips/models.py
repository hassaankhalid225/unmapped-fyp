from __future__ import annotations

import uuid
from datetime import date, datetime

from sqlalchemy import (
    Boolean,
    Date,
    DateTime,
    ForeignKey,
    Integer,
    SmallInteger,
    String,
    UniqueConstraint,
    func,
)
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.enums import TripStatus
from app.db.base import Base, Timestamps, UUIDPk, pg_enum
from app.db.geo import GeoPointType


class Trip(UUIDPk, Timestamps, Base):
    __tablename__ = "trips"

    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), index=True
    )
    title: Mapped[str] = mapped_column(String(120))
    region_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("regions.id"))
    start_location = mapped_column(GeoPointType, nullable=False)
    start_label: Mapped[str | None] = mapped_column(String(120))
    start_date: Mapped[date] = mapped_column(Date)
    days: Mapped[int] = mapped_column(SmallInteger)
    preferences: Mapped[dict] = mapped_column(JSONB, default=dict)
    current_version_no: Mapped[int] = mapped_column(Integer, default=1)
    status: Mapped[TripStatus] = mapped_column(pg_enum(TripStatus, "trip_status"), default=TripStatus.PLANNED)

    versions: Mapped[list[ItineraryVersion]] = relationship(
        back_populates="trip", cascade="all, delete-orphan", order_by="ItineraryVersion.version_no"
    )


class ItineraryVersion(UUIDPk, Base):
    __tablename__ = "itinerary_versions"
    __table_args__ = (UniqueConstraint("trip_id", "version_no"),)

    trip_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("trips.id", ondelete="CASCADE"), index=True
    )
    version_no: Mapped[int] = mapped_column(Integer)
    params: Mapped[dict] = mapped_column(JSONB, default=dict)
    summary: Mapped[dict] = mapped_column(JSONB, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    trip: Mapped[Trip] = relationship(back_populates="versions")
    stops: Mapped[list[ItineraryStop]] = relationship(
        cascade="all, delete-orphan",
        order_by="(ItineraryStop.day_index, ItineraryStop.order_index)",
        lazy="selectin",
    )


class ItineraryStop(UUIDPk, Base):
    __tablename__ = "itinerary_stops"

    version_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("itinerary_versions.id", ondelete="CASCADE"), index=True
    )
    day_index: Mapped[int] = mapped_column(SmallInteger)
    order_index: Mapped[int] = mapped_column(SmallInteger)
    place_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("places.id"))
    arrive_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    depart_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    travel_seconds: Mapped[int] = mapped_column(Integer)
    travel_meters: Mapped[int] = mapped_column(Integer)
    locked: Mapped[bool] = mapped_column(Boolean, default=False)
