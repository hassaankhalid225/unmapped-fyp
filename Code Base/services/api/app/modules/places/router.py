from __future__ import annotations

import uuid
from typing import Annotated

from fastapi import APIRouter, Header, Query, status

from app.api.deps import CurrentUser, SessionDep
from app.core.config import settings
from app.core.constants import PK_LAT_MAX, PK_LAT_MIN, PK_LNG_MAX, PK_LNG_MIN
from app.core.enums import PlaceCategory
from app.modules.places.schemas import Page, PlaceDetail, PlaceSummary
from app.modules.places.service import PlaceService
from app.modules.verification.schemas import (
    CandidateOut,
    CheckInIn,
    CheckInOut,
    PublicReviewOut,
    ReviewIn,
    ReviewOut,
    SubmissionIn,
)
from app.modules.verification.service import VerificationService, candidate_out

router = APIRouter(prefix="/places", tags=["places"])


@router.get("", response_model=Page[PlaceSummary])
async def list_places(
    session: SessionDep,
    region_id: uuid.UUID | None = None,
    category: PlaceCategory | None = None,
    hidden: bool | None = None,
    q: Annotated[str | None, Query(max_length=80)] = None,
    limit: Annotated[int, Query(ge=1, le=settings.page_limit_max)] = settings.page_limit_default,
    cursor: Annotated[str | None, Query(max_length=64)] = None,
) -> Page[PlaceSummary]:
    return await PlaceService(session).list(
        limit=limit,
        cursor=cursor,
        region_id=region_id,
        category=category.value if category else None,
        hidden=hidden,
        q=q,
    )


@router.get("/nearby", response_model=list[PlaceSummary])
async def nearby(
    session: SessionDep,
    lat: Annotated[float, Query(ge=PK_LAT_MIN, le=PK_LAT_MAX)],
    lng: Annotated[float, Query(ge=PK_LNG_MIN, le=PK_LNG_MAX)],
    radius_m: Annotated[int, Query(ge=100, le=50_000)] = 5000,
) -> list[PlaceSummary]:
    return await PlaceService(session).nearby(lat, lng, radius_m)


@router.get("/submissions/mine", response_model=list[CandidateOut])
async def list_my_submissions(
    user: CurrentUser,
    session: SessionDep,
    limit: Annotated[int, Query(ge=1, le=settings.page_limit_max)] = settings.page_limit_max,
) -> list[CandidateOut]:
    return await VerificationService(session).list_user_submissions(user.id, limit)


@router.get("/{place_id}", response_model=PlaceDetail)
async def detail(place_id: uuid.UUID, session: SessionDep) -> PlaceDetail:
    return await PlaceService(session).detail(place_id)


@router.get("/{place_id}/reviews", response_model=Page[PublicReviewOut])
async def list_reviews(
    place_id: uuid.UUID,
    session: SessionDep,
    limit: Annotated[int, Query(ge=1, le=settings.page_limit_max)] = settings.page_limit_default,
    cursor: Annotated[str | None, Query(max_length=64)] = None,
) -> Page[PublicReviewOut]:
    """Reviews of a verified place, newest first. Authors appear as a salted hash + first name."""
    return await VerificationService(session).list_reviews(place_id, limit, cursor)


@router.post("/{place_id}/checkins", response_model=CheckInOut, status_code=status.HTTP_201_CREATED)
async def check_in(
    place_id: uuid.UUID,
    data: CheckInIn,
    user: CurrentUser,
    session: SessionDep,
    idempotency_key: Annotated[
        str | None, Header(alias="Idempotency-Key", min_length=1, max_length=64)
    ] = None,
) -> CheckInOut:
    ci = await VerificationService(session).check_in(user.id, place_id, data, idempotency_key)
    return CheckInOut(
        id=ci.id, place_id=ci.place_id, distance_m=round(ci.distance_m, 1), created_at=ci.created_at
    )


@router.post("/{place_id}/reviews", response_model=ReviewOut, status_code=status.HTTP_201_CREATED)
async def review(place_id: uuid.UUID, data: ReviewIn, user: CurrentUser, session: SessionDep) -> ReviewOut:
    return ReviewOut.model_validate(await VerificationService(session).review(user.id, place_id, data))


@router.post("/submissions", response_model=CandidateOut, status_code=status.HTTP_201_CREATED)
async def submit(data: SubmissionIn, user: CurrentUser, session: SessionDep) -> CandidateOut:
    c = await VerificationService(session).submit(user.id, data)
    return candidate_out(c, data.lat, data.lng)
