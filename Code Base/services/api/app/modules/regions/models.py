from __future__ import annotations

from geoalchemy2 import Geometry
from sqlalchemy import Boolean, String
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base, UUIDPk
from app.db.geo import GeoPointType


class Region(UUIDPk, Base):
    __tablename__ = "regions"

    slug: Mapped[str] = mapped_column(String(64), unique=True, index=True)
    name: Mapped[str] = mapped_column(String(120))
    bbox = mapped_column(Geometry("POLYGON", srid=4326, spatial_index=False))
    center = mapped_column(GeoPointType)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
