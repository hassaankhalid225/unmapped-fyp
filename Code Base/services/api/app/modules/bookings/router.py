from __future__ import annotations

import uuid

from fastapi import APIRouter, status

from app.api.deps import CurrentUser, SessionDep
from app.modules.bookings.schemas import BookingCreate, BookingOut, ExperienceOut, GuideOut
from app.modules.bookings.service import BookingService

router = APIRouter(tags=["bookings"])


@router.get("/guides", response_model=list[GuideOut])
async def list_guides(
    session: SessionDep, region_id: uuid.UUID | None = None, q: str | None = None
) -> list[GuideOut]:
    return await BookingService(session).list_guides(region_id, q)


@router.get("/guides/{guide_id}", response_model=GuideOut)
async def get_guide(guide_id: uuid.UUID, session: SessionDep) -> GuideOut:
    return await BookingService(session).get_guide(guide_id)


@router.get("/experiences", response_model=list[ExperienceOut])
async def list_experiences(
    session: SessionDep,
    region_id: uuid.UUID | None = None,
    category: str | None = None,
    featured: bool = False,
) -> list[ExperienceOut]:
    return await BookingService(session).list_experiences(region_id, category, featured)


@router.get("/experiences/{experience_id}", response_model=ExperienceOut)
async def get_experience(experience_id: uuid.UUID, session: SessionDep) -> ExperienceOut:
    return await BookingService(session).get_experience(experience_id)


@router.post("/bookings", response_model=BookingOut, status_code=status.HTTP_201_CREATED)
async def create_booking(data: BookingCreate, user: CurrentUser, session: SessionDep) -> BookingOut:
    return await BookingService(session).create_booking(user.id, data)


@router.get("/bookings", response_model=list[BookingOut])
async def my_bookings(user: CurrentUser, session: SessionDep) -> list[BookingOut]:
    return await BookingService(session).list_user_bookings(user.id)


@router.patch("/bookings/{booking_id}/cancel", response_model=BookingOut)
async def cancel_booking(booking_id: uuid.UUID, user: CurrentUser, session: SessionDep) -> BookingOut:
    return await BookingService(session).cancel_user_booking(user.id, booking_id)
