from __future__ import annotations

import uuid

from pydantic import BaseModel


class RegionOut(BaseModel):
    id: uuid.UUID
    slug: str
    name: str
    center_lat: float
    center_lng: float
    bbox: tuple[float, float, float, float]  # min_lng, min_lat, max_lng, max_lat
