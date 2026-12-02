from __future__ import annotations

import uuid

from fastapi import APIRouter, status

from app.api.deps import CurrentUser, SessionDep
from app.modules.places.schemas import PlaceSummary
from app.modules.users.repository import UserRepository
from app.modules.users.schemas import (
    AchievementsOut,
    PassportOut,
    PreferencesIn,
    PreferencesOut,
    SavePlaceIn,
    UserOut,
    UserUpdate,
)
from app.modules.users.service import UserService

router = APIRouter(prefix="/users", tags=["users"])


def _svc(session) -> UserService:
    return UserService(UserRepository(session))


@router.get("/me", response_model=UserOut)
async def me(user: CurrentUser) -> UserOut:
    return UserOut.model_validate(user)


@router.patch("/me", response_model=UserOut)
async def update_me(data: UserUpdate, user: CurrentUser, session: SessionDep) -> UserOut:
    return UserOut.model_validate(await _svc(session).update_profile(user, data))


@router.get("/me/preferences", response_model=PreferencesOut)
async def get_preferences(user: CurrentUser) -> PreferencesOut:
    return UserService.preferences(user)


@router.put("/me/preferences", response_model=UserOut)
async def set_preferences(data: PreferencesIn, user: CurrentUser, session: SessionDep) -> UserOut:
    return UserOut.model_validate(await _svc(session).set_preferences(user, data))


@router.delete("/me", status_code=status.HTTP_204_NO_CONTENT)
async def delete_me(user: CurrentUser, session: SessionDep) -> None:
    await _svc(session).delete_account(user)


# --- saved places (wishlist)
@router.get("/me/saved-places", response_model=list[PlaceSummary])
async def list_saved_places(user: CurrentUser, session: SessionDep) -> list[PlaceSummary]:
    return await _svc(session).list_saved_places(user.id)


@router.post("/me/saved-places", response_model=PlaceSummary, status_code=status.HTTP_201_CREATED)
async def save_place_body(data: SavePlaceIn, user: CurrentUser, session: SessionDep) -> PlaceSummary:
    """Same as POST /me/saved-places/{place_id}, with the id in the body (API spec form)."""
    return await _svc(session).save_place(user.id, data.place_id)


@router.post("/me/saved-places/{place_id}", response_model=PlaceSummary, status_code=status.HTTP_201_CREATED)
async def save_place(place_id: uuid.UUID, user: CurrentUser, session: SessionDep) -> PlaceSummary:
    return await _svc(session).save_place(user.id, place_id)


@router.delete("/me/saved-places/{place_id}", status_code=status.HTTP_204_NO_CONTENT)
async def unsave_place(place_id: uuid.UUID, user: CurrentUser, session: SessionDep) -> None:
    await _svc(session).unsave_place(user.id, place_id)


# --- explorer passport (check-ins)
@router.get("/me/checkins", response_model=PassportOut)
async def my_checkins(user: CurrentUser, session: SessionDep) -> PassportOut:
    return await _svc(session).passport(user.id)


@router.get("/me/achievements", response_model=AchievementsOut)
async def my_achievements(user: CurrentUser, session: SessionDep) -> AchievementsOut:
    """Badges and explorer level, computed from check-ins, reviews, submissions and trips."""
    return await _svc(session).achievements(user.id)
