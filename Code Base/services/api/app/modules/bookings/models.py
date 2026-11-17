from __future__ import annotations

import uuid
from datetime import date

from sqlalchemy import ARRAY, Boolean, Date, Float, ForeignKey, Integer, SmallInteger, String, Text
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.core.enums import BookingStatus, BookingType, VehicleType
from app.db.base import Base, Timestamps, UUIDPk, pg_enum


class Guide(UUIDPk, Timestamps, Base):
    __tablename__ = "guides"

    region_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("regions.id"), index=True)
    full_name: Mapped[str] = mapped_column(String(120))
    phone: Mapped[str | None] = mapped_column(String(32))
    bio: Mapped[str | None] = mapped_column(Text)
    languages: Mapped[list[str]] = mapped_column(ARRAY(String(32)), default=list)
    specialties: Mapped[list[str]] = mapped_column(ARRAY(String(48)), default=list)
    vehicle_type: Mapped[VehicleType] = mapped_column(
        pg_enum(VehicleType, "vehicle_type"), default=VehicleType.SUV_4X4
    )
    daily_rate_pkr: Mapped[int] = mapped_column(Integer)
    rating: Mapped[float] = mapped_column(Float, default=4.8)
    trips_completed: Mapped[int] = mapped_column(Integer, default=0)
    avatar_url: Mapped[str | None] = mapped_column(Text)
    is_verified: Mapped[bool] = mapped_column(Boolean, default=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)


class Experience(UUIDPk, Timestamps, Base):
    __tablename__ = "experiences"

    region_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("regions.id"), index=True)
    slug: Mapped[str] = mapped_column(String(120), unique=True, index=True)
    title: Mapped[str] = mapped_column(String(160))
    subtitle: Mapped[str | None] = mapped_column(String(200))
    description: Mapped[str | None] = mapped_column(Text)
    duration_days: Mapped[int] = mapped_column(SmallInteger, default=3)
    price_pkr: Mapped[int] = mapped_column(Integer)
    rating: Mapped[float] = mapped_column(Float, default=4.8)
    review_count: Mapped[int] = mapped_column(Integer, default=0)
    category: Mapped[str] = mapped_column(String(48), default="Mountains")
    image_url: Mapped[str | None] = mapped_column(Text)
    inclusions: Mapped[list] = mapped_column(JSONB, default=list)
    highlights: Mapped[list] = mapped_column(JSONB, default=list)
    is_featured: Mapped[bool] = mapped_column(Boolean, default=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)


class Booking(UUIDPk, Timestamps, Base):
    __tablename__ = "bookings"

    booking_code: Mapped[str] = mapped_column(String(32), unique=True, index=True)
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), index=True
    )
    region_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("regions.id"), index=True)
    booking_type: Mapped[BookingType] = mapped_column(pg_enum(BookingType, "booking_type"))
    guide_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("guides.id", ondelete="SET NULL")
    )
    experience_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("experiences.id", ondelete="SET NULL")
    )
    start_date: Mapped[date] = mapped_column(Date)
    guests: Mapped[int] = mapped_column(SmallInteger, default=1)
    days: Mapped[int] = mapped_column(SmallInteger, default=1)
    total_pkr: Mapped[int] = mapped_column(Integer)
    commission_pkr: Mapped[int] = mapped_column(Integer)
    status: Mapped[BookingStatus] = mapped_column(
        pg_enum(BookingStatus, "booking_status"), default=BookingStatus.PENDING, index=True
    )
    notes: Mapped[str | None] = mapped_column(Text)
