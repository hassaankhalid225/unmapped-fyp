from __future__ import annotations

import uuid
from typing import Annotated

from fastapi import APIRouter, Path, Query, status

from app.api.deps import CurrentUser, SessionDep
from app.core.config import settings
from app.modules.bookings.schemas import BookingCreate, BookingOut, ExperienceOut, GuideOut
from app.modules.bookings.service import BookingService

router = APIRouter(tags=["bookings"])

ListLimit = Annotated[int, Query(ge=1, le=settings.page_limit_max)]


@router.get("/guides", response_model=list[GuideOut])
async def list_guides(
    session: SessionDep,
    region_id: uuid.UUID | None = None,
    q: Annotated[str | None, Query(max_length=80)] = None,
    limit: ListLimit = settings.page_limit_max,
) -> list[GuideOut]:
    return await BookingService(session).list_guides(region_id, q, limit)


@router.get("/guides/{guide_id}", response_model=GuideOut)
async def get_guide(guide_id: uuid.UUID, session: SessionDep) -> GuideOut:
    return await BookingService(session).get_guide(guide_id)


@router.get("/experiences", response_model=list[ExperienceOut])
async def list_experiences(
    session: SessionDep,
    region_id: uuid.UUID | None = None,
    category: Annotated[str | None, Query(max_length=48)] = None,
    featured: bool = False,
    featured_only: bool = False,
    limit: ListLimit = settings.page_limit_max,
) -> list[ExperienceOut]:
    """`featured` and `featured_only` are synonyms (app vs. API spec)."""
    return await BookingService(session).list_experiences(
        region_id, category, featured or featured_only, limit
    )


@router.get("/experiences/{experience_id}", response_model=ExperienceOut)
async def get_experience(
    experience_id: Annotated[str, Path(min_length=1, max_length=120, description="UUID or slug")],
    session: SessionDep,
) -> ExperienceOut:
    return await BookingService(session).get_experience(experience_id)


@router.post("/bookings", response_model=BookingOut, status_code=status.HTTP_201_CREATED)
async def create_booking(data: BookingCreate, user: CurrentUser, session: SessionDep) -> BookingOut:
    return await BookingService(session).create_booking(user.id, data)


@router.get("/bookings", response_model=list[BookingOut])
async def my_bookings(
    user: CurrentUser, session: SessionDep, limit: ListLimit = settings.page_limit_max
) -> list[BookingOut]:
    return await BookingService(session).list_user_bookings(user.id, limit)


@router.get("/bookings/{booking_id}", response_model=BookingOut)
async def get_booking(booking_id: uuid.UUID, user: CurrentUser, session: SessionDep) -> BookingOut:
    return await BookingService(session).get_user_booking(user.id, booking_id)


@router.patch("/bookings/{booking_id}/cancel", response_model=BookingOut)
async def cancel_booking(booking_id: uuid.UUID, user: CurrentUser, session: SessionDep) -> BookingOut:
    return await BookingService(session).cancel_user_booking(user.id, booking_id)
