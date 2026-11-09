from __future__ import annotations

import uuid
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, String, Text, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.core.enums import HazardSeverity, HazardSource, HazardType
from app.db.base import Base, UUIDPk, pg_enum
from app.db.geo import GeoAnyType


class HazardAlert(UUIDPk, Base):
    __tablename__ = "hazard_alerts"

    type: Mapped[HazardType] = mapped_column(pg_enum(HazardType, "hazard_type"))
    severity: Mapped[HazardSeverity] = mapped_column(pg_enum(HazardSeverity, "hazard_severity"))
    title: Mapped[str] = mapped_column(String(160))
    description: Mapped[str | None] = mapped_column(Text)
    geom = mapped_column(GeoAnyType, nullable=False)
    valid_from: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    valid_to: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), index=True)
    source: Mapped[HazardSource] = mapped_column(
        pg_enum(HazardSource, "hazard_source"), default=HazardSource.ADMIN
    )
    source_url: Mapped[str | None] = mapped_column(Text)
    created_by: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL")
    )
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
