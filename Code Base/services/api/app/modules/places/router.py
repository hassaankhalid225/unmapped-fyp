from __future__ import annotations

import uuid
from typing import Annotated

from fastapi import APIRouter, Header, Query, status

from app.api.deps import CurrentUser, SessionDep
from app.core.enums import PlaceCategory
from app.modules.places.schemas import Page, PlaceDetail, PlaceSummary
from app.modules.places.service import PlaceService
from app.modules.verification.schemas import (
    CandidateOut,
    CheckInIn,
    CheckInOut,
    ReviewIn,
    ReviewOut,
    SubmissionIn,
)
from app.modules.verification.service import VerificationService

router = APIRouter(prefix="/places", tags=["places"])


@router.get("", response_model=Page[PlaceSummary])
async def list_places(
    session: SessionDep,
    region_id: uuid.UUID | None = None,
    category: PlaceCategory | None = None,
    hidden: bool | None = None,
    q: Annotated[str | None, Query(max_length=80)] = None,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
    cursor: str | None = None,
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
    lat: float,
    lng: float,
    radius_m: Annotated[int, Query(ge=100, le=50_000)] = 5000,
) -> list[PlaceSummary]:
    return await PlaceService(session).nearby(lat, lng, radius_m)


@router.get("/{place_id}", response_model=PlaceDetail)
async def detail(place_id: uuid.UUID, session: SessionDep) -> PlaceDetail:
    return await PlaceService(session).detail(place_id)


@router.post("/{place_id}/checkins", response_model=CheckInOut, status_code=status.HTTP_201_CREATED)
async def check_in(
    place_id: uuid.UUID,
    data: CheckInIn,
    user: CurrentUser,
    session: SessionDep,
    idempotency_key: Annotated[str | None, Header(alias="Idempotency-Key")] = None,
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
    return CandidateOut(
        id=c.id,
        region_id=c.region_id,
        name=c.name,
        description=c.description,
        lat=data.lat,
        lng=data.lng,
        uncertainty_m=c.uncertainty_m,
        mention_count=c.mention_count,
        distinct_authors=c.distinct_authors,
        credibility=c.credibility,
        ml_scores=c.ml_scores or {},
        evidence=c.evidence or [],
        status=c.status,
        created_at=c.created_at,
    )


@router.get("/submissions/mine", response_model=list[CandidateOut])
async def list_my_submissions(user: CurrentUser, session: SessionDep) -> list[CandidateOut]:
    items = await VerificationService(session).list_user_submissions(user.id)
    out: list[CandidateOut] = []
    for c in items:
        # Extract lat/lng from WKT or evidence if present
        lat, lng = 0.0, 0.0
        out.append(
            CandidateOut(
                id=c.id,
                region_id=c.region_id,
                name=c.name,
                description=c.description,
                lat=lat,
                lng=lng,
                uncertainty_m=c.uncertainty_m,
                mention_count=c.mention_count,
                distinct_authors=c.distinct_authors,
                credibility=c.credibility,
                ml_scores=c.ml_scores or {},
                evidence=c.evidence or [],
                status=c.status,
                created_at=c.created_at,
            )
        )
    return out
