from __future__ import annotations

import uuid
from datetime import datetime

from sqlalchemy import (
    Boolean,
    DateTime,
    Float,
    ForeignKey,
    Index,
    Integer,
    SmallInteger,
    String,
    Text,
    UniqueConstraint,
    false,
    func,
)
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.core.enums import CandidateStatus
from app.db.base import Base, UUIDPk, pg_enum
from app.db.geo import GeoPointNullableType, GeoPointType


class SpotCandidate(UUIDPk, Base):
    """A possible hidden spot from ML or a user submission, awaiting moderation."""

    __tablename__ = "spot_candidates"

    region_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("regions.id"), index=True
    )
    name: Mapped[str] = mapped_column(String(160))
    description: Mapped[str | None] = mapped_column(Text)
    location = mapped_column(GeoPointNullableType, nullable=True)
    uncertainty_m: Mapped[int | None] = mapped_column(Integer)
    mention_count: Mapped[int] = mapped_column(Integer, default=1)
    distinct_authors: Mapped[int] = mapped_column(Integer, default=1)
    evidence: Mapped[list] = mapped_column(JSONB, default=list)
    ml_scores: Mapped[dict] = mapped_column(JSONB, default=dict)
    credibility: Mapped[float | None] = mapped_column(Float, index=True)
    model_version: Mapped[str | None] = mapped_column(String(200))  # M1|M2|M3 versions
    status: Mapped[CandidateStatus] = mapped_column(
        pg_enum(CandidateStatus, "candidate_status"), default=CandidateStatus.NEW, index=True
    )
    merged_into_place_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("places.id")
    )
    # SET NULL so account deletion (FR-AUTH-05) keeps the anonymous submission for moderation.
    submitted_by: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL")
    )
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class CheckIn(UUIDPk, Base):
    __tablename__ = "checkins"
    # Idempotency keys are scoped per user (offline queue replays, FR-OFF-03).
    __table_args__ = (UniqueConstraint("user_id", "idempotency_key"),)

    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), index=True
    )
    place_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("places.id", ondelete="CASCADE"), index=True
    )
    location = mapped_column(GeoPointType, nullable=False)
    distance_m: Mapped[float] = mapped_column(Float)
    photo_url: Mapped[str | None] = mapped_column(Text)
    idempotency_key: Mapped[str | None] = mapped_column(String(64))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class Review(UUIDPk, Base):
    __tablename__ = "reviews"
    __table_args__ = (
        UniqueConstraint("user_id", "place_id"),
        Index("ix_reviews_place_id_id", "place_id", "id"),  # GET /places/{id}/reviews pagination
    )

    user_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL")
    )
    place_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("places.id", ondelete="CASCADE"), index=True
    )
    rating: Mapped[int] = mapped_column(SmallInteger)
    body: Mapped[str | None] = mapped_column(Text)
    is_hidden: Mapped[bool] = mapped_column(Boolean, default=False, server_default=false())  # by a moderator
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
