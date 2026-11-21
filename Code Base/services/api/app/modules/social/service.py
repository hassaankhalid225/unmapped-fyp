from __future__ import annotations

import secrets
import uuid
from datetime import UTC, datetime, timedelta

from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.enums import GroupRole, NotificationType
from app.core.errors import DomainValidationError, ForbiddenError, NotFoundError
from app.modules.places.models import Place
from app.modules.social.models import FamilyShareSession, Notification, TripMember, TripPhoto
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
from app.modules.trips.models import Trip
from app.modules.users.models import User


class SocialService:
    def __init__(self, session: AsyncSession) -> None:
        self.s = session

    async def _is_member(self, trip_id: uuid.UUID, user_id: uuid.UUID) -> bool:
        member = await self.s.scalar(
            select(TripMember.id).where(TripMember.trip_id == trip_id, TripMember.user_id == user_id)
        )
        return member is not None

    async def _require_trip_owner(self, trip_id: uuid.UUID, user_id: uuid.UUID) -> Trip:
        trip = await self.s.get(Trip, trip_id)
        if trip is None:
            raise NotFoundError("Trip not found", code="trip_not_found")
        if trip.user_id != user_id:
            # Outsiders get 404 so trip ids cannot be probed (10-Security-Privacy §1).
            if not await self._is_member(trip_id, user_id):
                raise NotFoundError("Trip not found", code="trip_not_found")
            raise ForbiddenError("Only the trip owner can manage this trip", code="not_trip_owner")
        return trip

    async def _require_trip_access(self, trip_id: uuid.UUID, user_id: uuid.UUID) -> Trip:
        trip = await self.s.get(Trip, trip_id)
        if trip is None:
            raise NotFoundError("Trip not found", code="trip_not_found")
        if trip.user_id == user_id or await self._is_member(trip_id, user_id):
            return trip
        raise NotFoundError("Trip not found", code="trip_not_found")

    # -------------------------------------------------------- family live share
    def _share_out(
        self, s: FamilyShareSession, *, traveller_name: str | None = None, trip_title: str | None = None
    ) -> FamilyShareOut:
        now = datetime.now(UTC)
        active = s.revoked_at is None and s.expires_at > now
        out = FamilyShareOut.model_validate(s)
        out.is_active = active
        out.traveller_name = traveller_name
        out.trip_title = trip_title
        return out

    async def create_family_share(
        self, trip_id: uuid.UUID, user_id: uuid.UUID, data: FamilyShareCreate
    ) -> FamilyShareOut:
        trip = await self._require_trip_owner(trip_id, user_id)
        hours = min(data.duration_hours, settings.family_share_max_hours)
        share = FamilyShareSession(
            trip_id=trip.id,
            user_id=user_id,
            share_code=f"FAM-{secrets.token_urlsafe(8).upper()}",
            recipient_label=data.recipient_label,
            expires_at=datetime.now(UTC) + timedelta(hours=hours),
        )
        self.s.add(share)
        await self.s.flush()
        user = await self.s.get(User, user_id)
        return self._share_out(share, traveller_name=user.full_name if user else None, trip_title=trip.title)

    async def list_family_shares(self, trip_id: uuid.UUID, user_id: uuid.UUID) -> list[FamilyShareOut]:
        trip = await self._require_trip_owner(trip_id, user_id)
        rows = (
            await self.s.scalars(
                select(FamilyShareSession)
                .where(FamilyShareSession.trip_id == trip_id, FamilyShareSession.user_id == user_id)
                .order_by(FamilyShareSession.created_at.desc())
            )
        ).all()
        user = await self.s.get(User, user_id)
        tname = user.full_name if user else None
        return [self._share_out(r, traveller_name=tname, trip_title=trip.title) for r in rows]

    async def ping_family_share(
        self, share_code: str, user_id: uuid.UUID, data: FamilySharePingIn
    ) -> FamilyShareOut:
        share = await self.s.scalar(
            select(FamilyShareSession).where(FamilyShareSession.share_code == share_code)
        )
        if share is None or share.user_id != user_id:
            raise NotFoundError("Share session not found", code="share_not_found")
        now = datetime.now(UTC)
        if share.revoked_at is not None or share.expires_at <= now:
            raise DomainValidationError("Share session has expired or been revoked", code="share_expired")
        share.last_lat = data.lat
        share.last_lng = data.lng
        share.battery_pct = data.battery_pct
        share.last_ping_at = now
        await self.s.flush()
        trip = await self.s.get(Trip, share.trip_id)
        user = await self.s.get(User, share.user_id)
        return self._share_out(
            share,
            traveller_name=user.full_name if user else None,
            trip_title=trip.title if trip else None,
        )

    async def view_family_share(self, share_code: str) -> FamilyShareOut:
        share = await self.s.scalar(
            select(FamilyShareSession).where(FamilyShareSession.share_code == share_code)
        )
        if share is None:
            raise NotFoundError("Share link not found", code="share_not_found")
        now = datetime.now(UTC)
        if share.revoked_at is not None or share.expires_at <= now:
            raise NotFoundError("This location share link has expired or been revoked", code="share_expired")
        trip = await self.s.get(Trip, share.trip_id)
        user = await self.s.get(User, share.user_id)
        return self._share_out(
            share,
            traveller_name=user.full_name if user else None,
            trip_title=trip.title if trip else None,
        )

    async def revoke_family_share(self, trip_id: uuid.UUID, share_id: uuid.UUID, user_id: uuid.UUID) -> None:
        await self._require_trip_owner(trip_id, user_id)
        share = await self.s.get(FamilyShareSession, share_id)
        if share is None or share.trip_id != trip_id:
            raise NotFoundError("Share session not found", code="share_not_found")
        share.revoked_at = datetime.now(UTC)
        await self.s.flush()

    # -------------------------------------------------------------- group trips
    async def create_group_invite(self, trip_id: uuid.UUID, user_id: uuid.UUID) -> GroupInviteOut:
        trip = await self._require_trip_owner(trip_id, user_id)
        owner_row = await self.s.scalar(
            select(TripMember).where(TripMember.trip_id == trip.id, TripMember.user_id == user_id)
        )
        if owner_row is None:
            code = f"GRP-{secrets.token_hex(4).upper()}"
            owner_row = TripMember(trip_id=trip.id, user_id=user_id, role=GroupRole.OWNER, invite_code=code)
            self.s.add(owner_row)
            await self.s.flush()
        elif not owner_row.invite_code:
            owner_row.invite_code = f"GRP-{secrets.token_hex(4).upper()}"
            await self.s.flush()
        return GroupInviteOut(trip_id=trip.id, invite_code=owner_row.invite_code)

    async def join_group_trip(self, invite_code: str, user_id: uuid.UUID) -> TripMemberOut:
        inviter = await self.s.scalar(
            select(TripMember).where(TripMember.invite_code == invite_code.strip().upper())
        )
        if inviter is None:
            raise NotFoundError("Invalid group invite code", code="invalid_invite_code")

        existing = await self.s.scalar(
            select(TripMember).where(TripMember.trip_id == inviter.trip_id, TripMember.user_id == user_id)
        )
        if existing is None:
            existing = TripMember(trip_id=inviter.trip_id, user_id=user_id, role=GroupRole.MEMBER)
            self.s.add(existing)
            await self.s.flush()
        user = await self.s.get(User, user_id)
        assert user is not None
        return TripMemberOut(
            id=existing.id,
            trip_id=existing.trip_id,
            user_id=existing.user_id,
            full_name=user.full_name,
            avatar_url=user.avatar_url,
            role=existing.role,
            joined_at=existing.joined_at,
        )

    async def list_group_members(self, trip_id: uuid.UUID, user_id: uuid.UUID) -> list[TripMemberOut]:
        await self._require_trip_access(trip_id, user_id)
        rows = (
            await self.s.execute(
                select(TripMember, User)
                .join(User, User.id == TripMember.user_id)
                .where(TripMember.trip_id == trip_id)
                .order_by(TripMember.joined_at)
            )
        ).all()
        return [
            TripMemberOut(
                id=m.id,
                trip_id=m.trip_id,
                user_id=m.user_id,
                full_name=u.full_name,
                avatar_url=u.avatar_url,
                role=m.role,
                joined_at=m.joined_at,
            )
            for m, u in rows
        ]

    async def remove_group_member(self, trip_id: uuid.UUID, member_id: uuid.UUID, user_id: uuid.UUID) -> None:
        """`member_id` may be the membership row id or the member's user id (API spec form)."""
        trip = await self._require_trip_access(trip_id, user_id)
        member = await self.s.get(TripMember, member_id)
        if member is None or member.trip_id != trip_id:
            member = await self.s.scalar(
                select(TripMember).where(TripMember.trip_id == trip_id, TripMember.user_id == member_id)
            )
        if member is None:
            raise NotFoundError("Member not found", code="member_not_found")
        if trip.user_id != user_id and member.user_id != user_id:
            raise ForbiddenError("Cannot remove another group member", code="forbidden")
        if member.role == GroupRole.OWNER:
            raise DomainValidationError("Trip owner cannot be removed", code="cannot_remove_owner")
        await self.s.delete(member)

    # --------------------------------------------------------- trip photo album
    async def list_trip_photos(self, trip_id: uuid.UUID, user_id: uuid.UUID) -> list[TripPhotoOut]:
        await self._require_trip_access(trip_id, user_id)
        rows = (
            await self.s.scalars(
                select(TripPhoto).where(TripPhoto.trip_id == trip_id).order_by(TripPhoto.created_at.desc())
            )
        ).all()
        return [TripPhotoOut.model_validate(p) for p in rows]

    async def add_trip_photo(
        self, trip_id: uuid.UUID, user_id: uuid.UUID, data: TripPhotoCreate
    ) -> TripPhotoOut:
        await self._require_trip_access(trip_id, user_id)
        if data.place_id is not None and await self.s.get(Place, data.place_id) is None:
            raise NotFoundError("Place not found", code="place_not_found")
        photo = TripPhoto(
            trip_id=trip_id,
            user_id=user_id,
            place_id=data.place_id,
            image_url=data.image_url,
            caption=data.caption,
            taken_at=data.taken_at or datetime.now(UTC),
        )
        self.s.add(photo)
        await self.s.flush()
        return TripPhotoOut.model_validate(photo)

    async def delete_trip_photo(self, trip_id: uuid.UUID, photo_id: uuid.UUID, user_id: uuid.UUID) -> None:
        trip = await self._require_trip_access(trip_id, user_id)
        photo = await self.s.get(TripPhoto, photo_id)
        if photo is None or photo.trip_id != trip_id:
            raise NotFoundError("Photo not found", code="photo_not_found")
        if photo.user_id != user_id and trip.user_id != user_id:
            raise ForbiddenError("Cannot delete another member's photo", code="forbidden")
        await self.s.delete(photo)

    # ------------------------------------------------------------ notifications
    async def create_notification(
        self,
        user_id: uuid.UUID,
        type_: NotificationType,
        title: str,
        body: str,
        data: dict | None = None,
    ) -> Notification:
        n = Notification(user_id=user_id, type=type_, title=title, body=body, data=data or {})
        self.s.add(n)
        await self.s.flush()
        return n

    async def list_notifications(self, user_id: uuid.UUID, limit: int = 50) -> list[NotificationOut]:
        rows = (
            await self.s.scalars(
                select(Notification)
                .where(Notification.user_id == user_id)
                .order_by(Notification.created_at.desc())
                .limit(limit)
            )
        ).all()
        return [NotificationOut.model_validate(r) for r in rows]

    async def mark_read(self, user_id: uuid.UUID, notification_id: uuid.UUID) -> None:
        n = await self.s.get(Notification, notification_id)
        if n is None or n.user_id != user_id:
            raise NotFoundError("Notification not found", code="notification_not_found")
        n.is_read = True
        await self.s.flush()

    async def mark_all_read(self, user_id: uuid.UUID) -> None:
        await self.s.execute(
            update(Notification)
            .where(Notification.user_id == user_id, Notification.is_read.is_(False))
            .values(is_read=True)
        )
