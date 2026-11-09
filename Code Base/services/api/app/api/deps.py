"""Shared FastAPI dependencies."""

from __future__ import annotations

import uuid
from typing import Annotated

from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.enums import UserRole
from app.core.errors import ForbiddenError, UnauthorizedError
from app.core.security import decode_access_token
from app.db.session import get_session
from app.modules.users.models import User
from app.modules.users.repository import UserRepository

SessionDep = Annotated[AsyncSession, Depends(get_session)]
_bearer = HTTPBearer(auto_error=False)

_ROLE_RANK = {UserRole.TRAVELLER: 0, UserRole.MODERATOR: 1, UserRole.ADMIN: 2}


async def get_current_user(
    session: SessionDep,
    creds: Annotated[HTTPAuthorizationCredentials | None, Depends(_bearer)],
) -> User:
    if creds is None:
        raise UnauthorizedError("Missing bearer token", code="missing_token")
    payload = decode_access_token(creds.credentials)
    user = await UserRepository(session).get(uuid.UUID(payload["sub"]))
    if user is None or not user.is_active:
        raise UnauthorizedError("User not found or inactive", code="inactive_user")
    return user


CurrentUser = Annotated[User, Depends(get_current_user)]


def require_role(min_role: UserRole):
    async def _dep(user: CurrentUser) -> User:
        if _ROLE_RANK[user.role] < _ROLE_RANK[min_role]:
            raise ForbiddenError("Insufficient role")
        return user

    return _dep


ModeratorUser = Annotated[User, Depends(require_role(UserRole.MODERATOR))]
AdminUser = Annotated[User, Depends(require_role(UserRole.ADMIN))]
