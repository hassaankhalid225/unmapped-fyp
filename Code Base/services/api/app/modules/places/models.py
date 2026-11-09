from __future__ import annotations

import uuid

from sqlalchemy import ARRAY, Boolean, Float, ForeignKey, Integer, SmallInteger, String, Text
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.enums import PlaceCategory, PlaceSource, SafetyTier, VerificationStatus
from app.db.base import Base, Timestamps, UUIDPk, pg_enum
from app.db.geo import GeoPointType


class Place(UUIDPk, Timestamps, Base):
    __tablename__ = "places"

    region_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("regions.id"), index=True)
    name: Mapped[str] = mapped_column(String(160))
    name_ur: Mapped[str | None] = mapped_column(String(160))
    slug: Mapped[str] = mapped_column(String(180), unique=True)
    category: Mapped[PlaceCategory] = mapped_column(pg_enum(PlaceCategory, "place_category"))
    description: Mapped[str | None] = mapped_column(Text)
    location = mapped_column(GeoPointType, nullable=False)
    is_hidden: Mapped[bool] = mapped_column(Boolean, default=False)
    credibility: Mapped[float] = mapped_column(Float, default=0.5)
    safety_tier: Mapped[SafetyTier] = mapped_column(pg_enum(SafetyTier, "safety_tier"), default=SafetyTier.B)
    access_difficulty: Mapped[int] = mapped_column(SmallInteger, default=1)
    best_months: Mapped[list[int]] = mapped_column(ARRAY(SmallInteger), default=list)
    visit_duration_min: Mapped[int] = mapped_column(Integer, default=45)
    opening_hours: Mapped[dict | None] = mapped_column(JSONB)
    entry_fee_pkr: Mapped[int] = mapped_column(Integer, default=0)
    popularity: Mapped[float] = mapped_column(Float, default=0.5)
    verification_status: Mapped[VerificationStatus] = mapped_column(
        pg_enum(VerificationStatus, "verification_status"), default=VerificationStatus.PENDING, index=True
    )
    source: Mapped[PlaceSource] = mapped_column(
        pg_enum(PlaceSource, "place_source"), default=PlaceSource.ADMIN
    )
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)

    aliases: Mapped[list[PlaceAlias]] = relationship(cascade="all, delete-orphan", lazy="selectin")
    photos: Mapped[list[PlacePhoto]] = relationship(cascade="all, delete-orphan", lazy="selectin")


class PlaceAlias(UUIDPk, Base):
    __tablename__ = "place_aliases"

    place_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("places.id", ondelete="CASCADE"), index=True
    )
    alias: Mapped[str] = mapped_column(String(160))
    lang: Mapped[str] = mapped_column(String(10), default="en")


class PlacePhoto(UUIDPk, Base):
    __tablename__ = "place_photos"

    place_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("places.id", ondelete="CASCADE"), index=True
    )
    url: Mapped[str] = mapped_column(Text)
    attribution: Mapped[str | None] = mapped_column(String(255))
    source: Mapped[str] = mapped_column(String(16), default="admin")
    width: Mapped[int | None] = mapped_column(Integer)
    height: Mapped[int | None] = mapped_column(Integer)
