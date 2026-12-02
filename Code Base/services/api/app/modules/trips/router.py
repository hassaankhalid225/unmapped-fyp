from __future__ import annotations

import uuid
from typing import Annotated

from fastapi import APIRouter, Path, Query, Request, status

from app.api.deps import CurrentUser, SessionDep
from app.core.config import settings
from app.core.rate_limit import limiter
from app.modules.places.schemas import Page
from app.modules.trips.schemas import (
    OfflineBundle,
    ReadinessOut,
    RerouteRequest,
    TripCreate,
    TripDetail,
    TripListItem,
    TripUpdate,
    VersionOut,
)
from app.modules.trips.service import TripService

router = APIRouter(prefix="/trips", tags=["trips"])


@router.post("", response_model=TripDetail, status_code=status.HTTP_201_CREATED)
@limiter.limit(settings.rate_limit_trip_generate)
async def create_trip(
    request: Request, data: TripCreate, user: CurrentUser, session: SessionDep
) -> TripDetail:
    return await TripService(session).create(user.id, data)


@router.get("", response_model=Page[TripListItem])
async def list_trips(
    user: CurrentUser,
    session: SessionDep,
    limit: Annotated[int, Query(ge=1, le=50)] = 20,
    cursor: Annotated[str | None, Query(max_length=64)] = None,
) -> Page[TripListItem]:
    items, nxt = await TripService(session).list(user.id, limit, cursor)
    return Page[TripListItem](items=items, next_cursor=nxt)


@router.get("/{trip_id}", response_model=TripDetail)
async def get_trip(trip_id: uuid.UUID, user: CurrentUser, session: SessionDep) -> TripDetail:
    return await TripService(session).detail(user.id, trip_id)


@router.patch("/{trip_id}", response_model=TripDetail)
async def rename_trip(
    trip_id: uuid.UUID, data: TripUpdate, user: CurrentUser, session: SessionDep
) -> TripDetail:
    return await TripService(session).rename(user.id, trip_id, data.title)


@router.delete("/{trip_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_trip(trip_id: uuid.UUID, user: CurrentUser, session: SessionDep) -> None:
    await TripService(session).delete(user.id, trip_id)


@router.post("/{trip_id}/reroute", response_model=TripDetail)
@limiter.limit(settings.rate_limit_trip_generate)
async def reroute(
    request: Request, trip_id: uuid.UUID, data: RerouteRequest, user: CurrentUser, session: SessionDep
) -> TripDetail:
    return await TripService(session).reroute(user.id, trip_id, data)


@router.get("/{trip_id}/versions", response_model=list[VersionOut])
async def versions(trip_id: uuid.UUID, user: CurrentUser, session: SessionDep) -> list[VersionOut]:
    return [
        VersionOut(version_no=v.version_no, created_at=v.created_at, summary=v.summary, params=v.params)
        for v in await TripService(session).versions(user.id, trip_id)
    ]


@router.post("/{trip_id}/versions/{version_no}/restore", response_model=TripDetail)
async def restore(
    trip_id: uuid.UUID,
    version_no: Annotated[int, Path(ge=1)],
    user: CurrentUser,
    session: SessionDep,
) -> TripDetail:
    return await TripService(session).restore(user.id, trip_id, version_no)


@router.get("/{trip_id}/offline-bundle", response_model=OfflineBundle)
async def offline_bundle(trip_id: uuid.UUID, user: CurrentUser, session: SessionDep) -> OfflineBundle:
    return await TripService(session).offline_bundle(user.id, trip_id)


@router.get("/{trip_id}/readiness", response_model=ReadinessOut)
async def readiness(trip_id: uuid.UUID, user: CurrentUser, session: SessionDep) -> ReadinessOut:
    """Go / caution / no-go before leaving (hazards always win) and a weather-aware packing list."""
    return await TripService(session).readiness(user.id, trip_id)
