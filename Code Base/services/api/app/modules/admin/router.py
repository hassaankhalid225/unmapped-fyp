"""Admin & moderation endpoints (role >= moderator; user management needs admin)."""

from __future__ import annotations

import uuid
from typing import Annotated

from fastapi import APIRouter, Query, status
from sqlalchemy import func, select

from app.api.deps import AdminUser, ModeratorUser, SessionDep
from app.core.enums import CandidateStatus
from app.core.errors import ForbiddenError, NotFoundError
from app.core.validation import like_pattern
from app.db.geo import wkt_point
from app.ml.adapters import model_status
from app.modules.admin.models import AuditLog
from app.modules.admin.schemas import AdminUserOut, AdminUserPatch, AuditLogOut
from app.modules.admin.service import AuditService, StatsService
from app.modules.bookings.schemas import BookingOut, BookingStatusPatch
from app.modules.bookings.service import BookingService
from app.modules.hazards.schemas import HazardIn, HazardOut
from app.modules.hazards.service import HazardService
from app.modules.places.models import Place
from app.modules.places.repository import PlaceRepository
from app.modules.places.schemas import Page, PlaceDetail, PlaceSummary, PlaceUpsert
from app.modules.places.service import PlaceService
from app.modules.users.models import User
from app.modules.users.repository import UserRepository
from app.modules.verification.models import SpotCandidate
from app.modules.verification.schemas import ApproveIn, CandidateOut, MergeIn, RejectIn
from app.modules.verification.service import VerificationService, candidate_out, slugify

router = APIRouter(prefix="/admin", tags=["admin"])

CAND_LAT = func.ST_Y(func.ST_GeomFromWKB(func.ST_AsBinary(SpotCandidate.location))).label("lat")
CAND_LNG = func.ST_X(func.ST_GeomFromWKB(func.ST_AsBinary(SpotCandidate.location))).label("lng")


@router.get("/ml/models")
async def ml_models(_: ModeratorUser) -> dict:
    """Registered model versions/metrics vs. what this API process serves (M4, M5)."""
    return model_status()


@router.get("/stats")
async def stats(_: ModeratorUser, session: SessionDep) -> dict:
    return await StatsService(session).kpis()


@router.get("/analytics")
async def analytics(_: ModeratorUser, session: SessionDep, region_id: uuid.UUID | None = None) -> dict:
    return await StatsService(session).dashboard_analytics(region_id=region_id)


@router.get("/bookings", response_model=list[BookingOut])
async def admin_bookings(
    _: ModeratorUser, session: SessionDep, limit: Annotated[int, Query(ge=1, le=200)] = 100
) -> list[BookingOut]:
    return await BookingService(session).list_all_bookings(limit=limit)


@router.patch("/bookings/{booking_id}", response_model=BookingOut)
async def patch_booking(
    booking_id: uuid.UUID, data: BookingStatusPatch, actor: ModeratorUser, session: SessionDep
) -> BookingOut:
    out = await BookingService(session).update_status_admin(booking_id, data.status)
    await AuditService(session).log(
        actor.id, "booking.status", "booking", booking_id, {"status": data.status.value}
    )
    return out


# ------------------------------------------------------------------ candidates
@router.get("/candidates", response_model=list[CandidateOut])
async def candidates(
    _: ModeratorUser,
    session: SessionDep,
    status_: Annotated[CandidateStatus | None, Query(alias="status")] = CandidateStatus.NEW,
    region_id: uuid.UUID | None = None,
    limit: Annotated[int, Query(ge=1, le=200)] = 50,
) -> list[CandidateOut]:
    stmt = select(SpotCandidate, CAND_LAT, CAND_LNG)
    if status_:
        stmt = stmt.where(SpotCandidate.status == status_)
    if region_id:
        stmt = stmt.where(SpotCandidate.region_id == region_id)
    stmt = stmt.order_by(SpotCandidate.credibility.desc().nulls_last(), SpotCandidate.created_at).limit(limit)
    return [candidate_out(c, lat, lng) for c, lat, lng in (await session.execute(stmt)).all()]


@router.post("/candidates/{cid}/approve", response_model=PlaceDetail)
async def approve(cid: uuid.UUID, data: ApproveIn, user: ModeratorUser, session: SessionDep) -> PlaceDetail:
    place = await VerificationService(session).approve(user.id, cid, data)
    return await PlaceService(session).detail(place.id, include_unverified=True)


@router.post("/candidates/{cid}/reject", status_code=status.HTTP_204_NO_CONTENT)
async def reject(cid: uuid.UUID, data: RejectIn, user: ModeratorUser, session: SessionDep) -> None:
    await VerificationService(session).reject(user.id, cid, data.reason)


@router.post("/candidates/{cid}/merge", status_code=status.HTTP_204_NO_CONTENT)
async def merge(cid: uuid.UUID, data: MergeIn, user: ModeratorUser, session: SessionDep) -> None:
    await VerificationService(session).merge(user.id, cid, data.place_id)


# ---------------------------------------------------------------------- places
@router.get("/places", response_model=Page[PlaceSummary])
async def admin_places(
    _: ModeratorUser,
    session: SessionDep,
    region_id: uuid.UUID | None = None,
    q: Annotated[str | None, Query(max_length=80)] = None,
    limit: Annotated[int, Query(ge=1, le=100)] = 50,
    cursor: Annotated[str | None, Query(max_length=64)] = None,
) -> Page[PlaceSummary]:
    return await PlaceService(session).list(
        limit=limit, cursor=cursor, region_id=region_id, q=q, verified_only=False
    )


@router.post("/places", response_model=PlaceDetail, status_code=status.HTTP_201_CREATED)
async def create_place(data: PlaceUpsert, user: ModeratorUser, session: SessionDep) -> PlaceDetail:
    fields = data.model_dump(exclude={"lat", "lng"})
    place = await PlaceRepository(session).add(
        Place(**fields, slug=slugify(data.name), location=wkt_point(data.lat, data.lng))
    )
    await AuditService(session).log(user.id, "place.create", "place", place.id, data.model_dump(mode="json"))
    return await PlaceService(session).detail(place.id, include_unverified=True)


@router.put("/places/{place_id}", response_model=PlaceDetail)
async def update_place(
    place_id: uuid.UUID, data: PlaceUpsert, user: ModeratorUser, session: SessionDep
) -> PlaceDetail:
    place = await PlaceRepository(session).get_model(place_id)
    if place is None:
        raise NotFoundError("Place not found", code="place_not_found")
    for k, v in data.model_dump(exclude={"lat", "lng"}).items():
        setattr(place, k, v)
    place.location = wkt_point(data.lat, data.lng)
    await AuditService(session).log(user.id, "place.update", "place", place.id, data.model_dump(mode="json"))
    await session.flush()
    return await PlaceService(session).detail(place.id, include_unverified=True)


@router.delete("/places/{place_id}", status_code=status.HTTP_204_NO_CONTENT)
async def deactivate_place(place_id: uuid.UUID, user: ModeratorUser, session: SessionDep) -> None:
    place = await PlaceRepository(session).get_model(place_id)
    if place is None:
        raise NotFoundError("Place not found", code="place_not_found")
    place.is_active = False
    await AuditService(session).log(user.id, "place.deactivate", "place", place.id, {})


# --------------------------------------------------------------------- hazards
@router.post("/hazards", response_model=HazardOut, status_code=status.HTTP_201_CREATED)
async def create_hazard(data: HazardIn, user: ModeratorUser, session: SessionDep) -> HazardOut:
    return await HazardService(session).create(user.id, data)


@router.post("/hazards/{alert_id}/expire", status_code=status.HTTP_204_NO_CONTENT)
async def expire_hazard(alert_id: uuid.UUID, user: ModeratorUser, session: SessionDep) -> None:
    await HazardService(session).expire(user.id, alert_id)


# ----------------------------------------------------------------------- users
@router.get("/users", response_model=list[AdminUserOut])
async def users(
    _: AdminUser,
    session: SessionDep,
    q: Annotated[str | None, Query(max_length=80)] = None,
    limit: Annotated[int, Query(ge=1, le=200)] = 50,
) -> list[AdminUserOut]:
    stmt = select(User).order_by(User.created_at.desc()).limit(limit)
    if q:
        pat = like_pattern(q)
        stmt = stmt.where(User.email.ilike(pat, escape="\\") | User.full_name.ilike(pat, escape="\\"))
    return [AdminUserOut.model_validate(u) for u in (await session.scalars(stmt)).all()]


@router.patch("/users/{user_id}", response_model=AdminUserOut)
async def patch_user(
    user_id: uuid.UUID, data: AdminUserPatch, actor: AdminUser, session: SessionDep
) -> AdminUserOut:
    u = await session.get(User, user_id)
    if u is None:
        raise NotFoundError("User not found", code="user_not_found")
    if u.id == actor.id:
        # Prevents an admin from locking themselves (and possibly everyone) out.
        raise ForbiddenError("Admins cannot change their own role or status", code="self_modification")
    changes = data.model_dump(exclude_unset=True)
    for k, v in changes.items():
        setattr(u, k, v)
    if changes.get("is_active") is False:
        await UserRepository(session).revoke_all_refresh(u.id)  # suspended users lose their sessions
    await AuditService(session).log(
        actor.id, "user.patch", "user", u.id, data.model_dump(mode="json", exclude_unset=True)
    )
    return AdminUserOut.model_validate(u)


@router.get("/audit-logs", response_model=list[AuditLogOut])
async def audit_logs(
    _: AdminUser, session: SessionDep, limit: Annotated[int, Query(ge=1, le=200)] = 100
) -> list[AuditLogOut]:
    rows = await session.scalars(select(AuditLog).order_by(AuditLog.created_at.desc()).limit(limit))
    return [AuditLogOut.model_validate(r) for r in rows.all()]
