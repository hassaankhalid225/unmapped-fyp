from __future__ import annotations

from fastapi import APIRouter

from app.api.deps import SessionDep
from app.core.errors import NotFoundError
from app.modules.regions.repository import RegionRepository
from app.modules.regions.schemas import RegionOut

router = APIRouter(prefix="/regions", tags=["regions"])


def to_out(row) -> RegionOut:
    r = row.Region
    return RegionOut(
        id=r.id,
        slug=r.slug,
        name=r.name,
        center_lat=row.lat,
        center_lng=row.lng,
        bbox=(row.min_lng, row.min_lat, row.max_lng, row.max_lat),
    )


@router.get("", response_model=list[RegionOut])
async def list_regions(session: SessionDep) -> list[RegionOut]:
    return [to_out(r) for r in await RegionRepository(session).list_active()]


@router.get("/{slug}", response_model=RegionOut)
async def get_region(slug: str, session: SessionDep) -> RegionOut:
    row = await RegionRepository(session).get_by_slug(slug)
    if row is None:
        raise NotFoundError("Region not found", code="region_not_found")
    return to_out(row)
