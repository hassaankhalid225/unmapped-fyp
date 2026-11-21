from __future__ import annotations

import uuid
from typing import Annotated

from fastapi import APIRouter, Path, Query, Request, status

from app.api.deps import CurrentUser, SessionDep
from app.core.config import settings
from app.core.rate_limit import limiter
from app.modules.social.schemas import (
    FamilyShareCreate,
    FamilyShareOut,
    FamilySharePingIn,
    GroupInviteOut,
    NotificationOut,
    TripMemberOut,
    TripPhotoCreate,
    TripPhotoOut,
)
from app.modules.social.service import SocialService

router = APIRouter(tags=["social"])


# -------------------------------------------------------- family live location
@router.post("/trips/{trip_id}/shares", response_model=FamilyShareOut, status_code=status.HTTP_201_CREATED)
async def create_family_share(
    trip_id: uuid.UUID, data: FamilyShareCreate, user: CurrentUser, session: SessionDep
) -> FamilyShareOut:
    return await SocialService(session).create_family_share(trip_id, user.id, data)


@router.get("/trips/{trip_id}/shares", response_model=list[FamilyShareOut])
async def list_family_shares(
    trip_id: uuid.UUID, user: CurrentUser, session: SessionDep
) -> list[FamilyShareOut]:
    return await SocialService(session).list_family_shares(trip_id, user.id)


ShareCode = Annotated[str, Path(min_length=4, max_length=32)]


@router.post("/trips/shares/{share_code}/ping", response_model=FamilyShareOut)
async def ping_family_share(
    share_code: ShareCode, data: FamilySharePingIn, user: CurrentUser, session: SessionDep
) -> FamilyShareOut:
    return await SocialService(session).ping_family_share(share_code, user.id, data)


@router.get("/trips/shares/{share_code}", response_model=FamilyShareOut)
@limiter.limit(settings.rate_limit_public)
async def view_family_share(request: Request, share_code: ShareCode, session: SessionDep) -> FamilyShareOut:
    """Public time-bound read-only endpoint for family members holding the share code."""
    return await SocialService(session).view_family_share(share_code)


@router.delete("/trips/{trip_id}/shares/{share_id}", status_code=status.HTTP_204_NO_CONTENT)
async def revoke_family_share(
    trip_id: uuid.UUID, share_id: uuid.UUID, user: CurrentUser, session: SessionDep
) -> None:
    await SocialService(session).revoke_family_share(trip_id, share_id, user.id)


# ------------------------------------------------------------------ group trips
@router.post("/trips/{trip_id}/invite", response_model=GroupInviteOut)
async def create_group_invite(trip_id: uuid.UUID, user: CurrentUser, session: SessionDep) -> GroupInviteOut:
    return await SocialService(session).create_group_invite(trip_id, user.id)


@router.post("/trips/join/{invite_code}", response_model=TripMemberOut)
@limiter.limit(settings.rate_limit_public)
async def join_group_trip(
    request: Request,
    invite_code: Annotated[str, Path(min_length=4, max_length=24)],
    user: CurrentUser,
    session: SessionDep,
) -> TripMemberOut:
    return await SocialService(session).join_group_trip(invite_code, user.id)


@router.get("/trips/{trip_id}/members", response_model=list[TripMemberOut])
async def list_group_members(
    trip_id: uuid.UUID, user: CurrentUser, session: SessionDep
) -> list[TripMemberOut]:
    return await SocialService(session).list_group_members(trip_id, user.id)


@router.delete("/trips/{trip_id}/members/{member_id}", status_code=status.HTTP_204_NO_CONTENT)
async def remove_group_member(
    trip_id: uuid.UUID, member_id: uuid.UUID, user: CurrentUser, session: SessionDep
) -> None:
    await SocialService(session).remove_group_member(trip_id, member_id, user.id)


# ------------------------------------------------------------ trip photo album
@router.get("/trips/{trip_id}/photos", response_model=list[TripPhotoOut])
async def list_trip_photos(trip_id: uuid.UUID, user: CurrentUser, session: SessionDep) -> list[TripPhotoOut]:
    return await SocialService(session).list_trip_photos(trip_id, user.id)


@router.post("/trips/{trip_id}/photos", response_model=TripPhotoOut, status_code=status.HTTP_201_CREATED)
async def add_trip_photo(
    trip_id: uuid.UUID, data: TripPhotoCreate, user: CurrentUser, session: SessionDep
) -> TripPhotoOut:
    return await SocialService(session).add_trip_photo(trip_id, user.id, data)


@router.delete("/trips/{trip_id}/photos/{photo_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_trip_photo(
    trip_id: uuid.UUID, photo_id: uuid.UUID, user: CurrentUser, session: SessionDep
) -> None:
    await SocialService(session).delete_trip_photo(trip_id, photo_id, user.id)


# --------------------------------------------------------------- notifications
@router.get("/notifications", response_model=list[NotificationOut])
async def list_notifications(
    user: CurrentUser,
    session: SessionDep,
    limit: Annotated[int, Query(ge=1, le=settings.page_limit_max)] = 50,
) -> list[NotificationOut]:
    return await SocialService(session).list_notifications(user.id, limit)


@router.patch("/notifications/{notification_id}/read", status_code=status.HTTP_204_NO_CONTENT)
@router.post("/notifications/{notification_id}/read", status_code=status.HTTP_204_NO_CONTENT)
async def mark_notification_read(notification_id: uuid.UUID, user: CurrentUser, session: SessionDep) -> None:
    await SocialService(session).mark_read(user.id, notification_id)


@router.post("/notifications/read-all", status_code=status.HTTP_204_NO_CONTENT)
async def mark_all_notifications_read(user: CurrentUser, session: SessionDep) -> None:
    await SocialService(session).mark_all_read(user.id)
