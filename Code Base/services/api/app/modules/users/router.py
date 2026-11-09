from __future__ import annotations

from fastapi import APIRouter, status

from app.api.deps import CurrentUser, SessionDep
from app.modules.users.repository import UserRepository
from app.modules.users.schemas import PreferencesIn, UserOut, UserUpdate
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


@router.put("/me/preferences", response_model=UserOut)
async def set_preferences(data: PreferencesIn, user: CurrentUser, session: SessionDep) -> UserOut:
    return UserOut.model_validate(await _svc(session).set_preferences(user, data))


@router.delete("/me", status_code=status.HTTP_204_NO_CONTENT)
async def delete_me(user: CurrentUser, session: SessionDep) -> None:
    await _svc(session).delete_account(user)
