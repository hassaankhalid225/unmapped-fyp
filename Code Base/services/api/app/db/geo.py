"""PostGIS helpers."""

from __future__ import annotations

from geoalchemy2 import Geography
from geoalchemy2.elements import WKBElement
from geoalchemy2.shape import to_shape
from sqlalchemy import func
from sqlalchemy.sql.elements import ColumnElement

# GiST indexes are created explicitly in migrations.
GeoPointType = Geography(geometry_type="POINT", srid=4326, spatial_index=False)
GeoAnyType = Geography(geometry_type="GEOMETRY", srid=4326, spatial_index=False)
GeoPointNullableType = Geography(geometry_type="POINT", srid=4326, spatial_index=False, nullable=True)


def point(lat: float, lng: float) -> ColumnElement:
    return func.ST_SetSRID(func.ST_MakePoint(lng, lat), 4326)


def wkt_point(lat: float, lng: float) -> str:
    return f"SRID=4326;POINT({lng} {lat})"


def latlng(value: WKBElement | None) -> tuple[float, float] | None:
    if value is None:
        return None
    p = to_shape(value)
    return (p.y, p.x)
