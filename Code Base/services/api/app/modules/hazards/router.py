from __future__ import annotations

from fastapi import APIRouter, Query

from app.api.deps import SessionDep
from app.core.errors import DomainValidationError
from app.modules.hazards.schemas import HazardOut
from app.modules.hazards.service import HazardService

router = APIRouter(prefix="/hazards", tags=["hazards"])


def parse_bbox(bbox: str) -> tuple[float, float, float, float]:
    try:
        a, b, c, d = (float(x) for x in bbox.split(","))
    except ValueError as e:
        raise DomainValidationError("bbox must be minLng,minLat,maxLng,maxLat", code="bad_bbox") from e
    return a, b, c, d


@router.get("/active", response_model=list[HazardOut])
async def active(session: SessionDep, bbox: str = Query(examples=["72.0,34.5,73.0,35.2"])) -> list[HazardOut]:
    return await HazardService(session).active(parse_bbox(bbox))
