from __future__ import annotations

import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.core.enums import GroupRole, NotificationType
from app.core.validation import SafeUrl


# --- Family Live Location Sharing
class FamilyShareCreate(BaseModel):
    recipient_label: str = Field(default="Family", min_length=1, max_length=80)
    duration_hours: int = Field(default=12, ge=1, le=72)


class FamilySharePingIn(BaseModel):
    lat: float = Field(ge=-90, le=90)
    lng: float = Field(ge=-180, le=180)
    battery_pct: int | None = Field(default=None, ge=0, le=100)


class FamilyShareOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    trip_id: uuid.UUID
    share_code: str
    recipient_label: str
    traveller_name: str | None = None
    trip_title: str | None = None
    last_lat: float | None = None
    last_lng: float | None = None
    battery_pct: int | None = None
    last_ping_at: datetime | None = None
    expires_at: datetime
    revoked_at: datetime | None = None
    is_active: bool = True


# --- Group Trips
class GroupInviteOut(BaseModel):
    trip_id: uuid.UUID
    invite_code: str


class TripMemberOut(BaseModel):
    id: uuid.UUID
    trip_id: uuid.UUID
    user_id: uuid.UUID
    full_name: str
    avatar_url: str | None = None
    role: GroupRole
    joined_at: datetime


# --- Trip Photo Album
class TripPhotoCreate(BaseModel):
    image_url: SafeUrl
    caption: str | None = Field(default=None, max_length=300)
    place_id: uuid.UUID | None = None
    taken_at: datetime | None = None


class TripPhotoOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    trip_id: uuid.UUID
    user_id: uuid.UUID
    place_id: uuid.UUID | None = None
    image_url: str
    caption: str | None = None
    taken_at: datetime | None = None
    created_at: datetime


# --- Notifications
class NotificationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    type: NotificationType
    title: str
    body: str
    data: dict
    is_read: bool
    created_at: datetime
