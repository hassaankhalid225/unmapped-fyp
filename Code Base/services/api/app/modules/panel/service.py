"""Everything the admin panel reads and writes, in one place.

`state()` returns the live data for all pages. Writes go to the same tables the mobile app
reads, so a change in the panel shows in the app on its next request.
"""

from __future__ import annotations

import uuid
from datetime import UTC, datetime, timedelta

from sqlalchemy import func, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.enums import PlaceSource, UserRole, VerificationStatus
from app.core.errors import DomainValidationError, ForbiddenError, NotFoundError
from app.db.geo import wkt_point
from app.db.ids import uuid7
from app.modules.admin.models import AuditLog
from app.modules.admin.service import AuditService
from app.modules.bookings.models import Booking, Experience, Guide
from app.modules.hazards.models import HazardAlert
from app.modules.hazards.repository import GEOJSON
from app.modules.hazards.service import HazardService
from app.modules.hazards.service import to_out as hazard_out
from app.modules.panel.models import AdminRecord
from app.modules.panel.schemas import (
    PanelHazardCreate,
    PanelHazardPatch,
    PanelPlaceCreate,
    PanelPlacePatch,
    PanelReviewPatch,
)
from app.modules.places.models import Place, PlaceAlias, PlacePhoto
from app.modules.places.repository import LAT, LNG
from app.modules.regions.models import Region
from app.modules.social.models import TripMember
from app.modules.trips.models import ItineraryStop, ItineraryVersion, Trip
from app.modules.users.models import User
from app.modules.verification.models import Review, SpotCandidate
from app.modules.verification.service import candidate_out, slugify

ROW_LIMIT = 500
STAFF_ROLES = (UserRole.MODERATOR, UserRole.ADMIN)

# Record kinds the panel may write directly. Admin-only kinds hold platform-wide or personal data.
MODERATOR_KINDS = {"candidate", "service", "route"}
ADMIN_KINDS = {"itinerary", "settings"}
# A checklist is saved while the moderator types, so it would flood the audit log.
UNAUDITED_KINDS = {"candidate"}

CAND_LAT = func.ST_Y(func.ST_GeomFromWKB(func.ST_AsBinary(SpotCandidate.location))).label("lat")
CAND_LNG = func.ST_X(func.ST_GeomFromWKB(func.ST_AsBinary(SpotCandidate.location))).label("lng")


def _user(u: User) -> dict:
    return {
        "id": u.id,
        "email": u.email,
        "full_name": u.full_name,
        "role": u.role,
        "is_active": u.is_active,
        "created_at": u.created_at,
        "updated_at": u.updated_at,
    }


class PanelService:
    def __init__(self, session: AsyncSession) -> None:
        self.s = session
        self.audit = AuditService(session)

    # -------------------------------------------------------------------- read
    async def state(self, me: User) -> dict:
        """Moderators get no user accounts, trips, bookings or audit log (data minimisation)."""
        is_admin = me.role == UserRole.ADMIN
        staff = (
            await self.s.scalars(select(User).where(User.role.in_(STAFF_ROLES)).order_by(User.created_at))
        ).all()
        records: dict[str, dict[str, dict]] = {}
        for r in (await self.s.scalars(select(AdminRecord))).all():
            if is_admin or r.kind != "itinerary":
                records.setdefault(r.kind, {})[r.key] = r.data
        out: dict = {
            "me": _user(me),
            "regions": await self._regions(),
            "places": await self._places(),
            "candidates": await self._candidates(),
            "hazards": await self._hazards(),
            "reviews": await self._reviews(full=is_admin),
            "staff": [_user(u) for u in staff] if is_admin else [_user(me)],
            "records": records,
            "users": [],
            "trips": [],
            "bookings": [],
            "audit_logs": [],
        }
        if is_admin:
            out["users"] = [
                _user(u)
                for u in (
                    await self.s.scalars(
                        select(User)
                        .where(User.role == UserRole.TRAVELLER)
                        .order_by(User.created_at.desc())
                        .limit(ROW_LIMIT)
                    )
                ).all()
            ]
            out["trips"] = await self._trips()
            out["bookings"] = await self._bookings()
            out["audit_logs"] = await self._audit_logs()
        return out

    async def _regions(self) -> list[dict]:
        """With their borders, so the panel can check a location before it is sent."""
        box = Region.bbox
        rows = await self.s.execute(
            select(
                Region.id,
                Region.slug,
                Region.name,
                func.ST_XMin(box).label("west"),
                func.ST_YMin(box).label("south"),
                func.ST_XMax(box).label("east"),
                func.ST_YMax(box).label("north"),
            )
            .where(Region.is_active)
            .order_by(Region.name)
        )
        return [dict(r) for r in rows.mappings().all()]

    async def _places(self) -> list[dict]:
        ratings = {
            pid: (float(avg), cnt)
            for pid, avg, cnt in (
                await self.s.execute(
                    select(Review.place_id, func.avg(Review.rating), func.count())
                    .where(~Review.is_hidden)
                    .group_by(Review.place_id)
                )
            ).all()
        }
        rows = (
            await self.s.execute(
                select(Place, LAT, LNG).where(Place.is_active).order_by(Place.name).limit(ROW_LIMIT)
            )
        ).all()
        return [
            {
                "id": p.id,
                "region_id": p.region_id,
                "name": p.name,
                "description": p.description,
                "category": p.category,
                "lat": lat,
                "lng": lng,
                "is_hidden": p.is_hidden,
                "credibility": p.credibility,
                "popularity": p.popularity,
                "safety_tier": p.safety_tier,
                "access_difficulty": p.access_difficulty,
                "best_months": p.best_months or [],
                "visit_duration_min": p.visit_duration_min,
                "entry_fee_pkr": p.entry_fee_pkr,
                "verification_status": p.verification_status,
                "source": p.source,
                "photos": [ph.url for ph in p.photos],
                "rating_avg": round(ratings[p.id][0], 2) if p.id in ratings else None,
                "rating_count": ratings[p.id][1] if p.id in ratings else 0,
                "created_at": p.created_at,
                "updated_at": p.updated_at,
            }
            for p, lat, lng in rows
        ]

    async def _candidates(self) -> list[dict]:
        rows = (
            await self.s.execute(
                select(SpotCandidate, CAND_LAT, CAND_LNG)
                .order_by(SpotCandidate.credibility.desc().nulls_last(), SpotCandidate.created_at)
                .limit(ROW_LIMIT)
            )
        ).all()
        return [
            candidate_out(c, lat, lng).model_dump()
            | {"merged_into_place_id": c.merged_into_place_id, "from_user": c.submitted_by is not None}
            for c, lat, lng in rows
        ]

    async def _hazards(self) -> list[dict]:
        rows = (
            await self.s.execute(
                select(HazardAlert, GEOJSON, User.full_name)
                .outerjoin(User, User.id == HazardAlert.created_by)
                .order_by(HazardAlert.created_at.desc())
                .limit(ROW_LIMIT)
            )
        ).all()
        return [
            hazard_out(r).model_dump()
            | {"created_at": r.HazardAlert.created_at, "created_by_name": r.full_name}
            for r in rows
        ]

    async def _reviews(self, *, full: bool) -> list[dict]:
        """Moderators see the same first name the app shows, not the account behind it."""
        rows = (
            await self.s.execute(
                select(Review, Place.name, User.full_name)
                .join(Place, Place.id == Review.place_id)
                .outerjoin(User, User.id == Review.user_id)
                .order_by(Review.created_at.desc())
                .limit(ROW_LIMIT)
            )
        ).all()
        return [
            {
                "id": r.id,
                "place_id": r.place_id,
                "place_name": place,
                "author_id": r.user_id if full else None,
                "author_name": author if full or not author else author.split()[0],
                "rating": r.rating,
                "body": r.body,
                "is_hidden": r.is_hidden,
                "created_at": r.created_at,
            }
            for r, place, author in rows
        ]

    async def _trips(self) -> list[dict]:
        rows = (
            await self.s.execute(
                select(Trip, User.full_name, Region.name)
                .join(User, User.id == Trip.user_id)
                .join(Region, Region.id == Trip.region_id)
                .order_by(Trip.created_at.desc())
                .limit(ROW_LIMIT)
            )
        ).all()
        ids = [t.id for t, _, _ in rows]
        stops: dict[uuid.UUID, list[tuple[str, int]]] = {}
        members: dict[uuid.UUID, list[dict]] = {}
        if ids:
            for trip_id, name, secs in (
                await self.s.execute(
                    select(Trip.id, Place.name, ItineraryStop.travel_seconds)
                    .join(
                        ItineraryVersion,
                        (ItineraryVersion.trip_id == Trip.id)
                        & (ItineraryVersion.version_no == Trip.current_version_no),
                    )
                    .join(ItineraryStop, ItineraryStop.version_id == ItineraryVersion.id)
                    .join(Place, Place.id == ItineraryStop.place_id)
                    .where(Trip.id.in_(ids))
                    .order_by(ItineraryStop.day_index, ItineraryStop.order_index)
                )
            ).all():
                stops.setdefault(trip_id, []).append((name, secs))
            for trip_id, uid, name, role in (
                await self.s.execute(
                    select(TripMember.trip_id, User.id, User.full_name, TripMember.role)
                    .join(User, User.id == TripMember.user_id)
                    .where(TripMember.trip_id.in_(ids))
                    .order_by(TripMember.joined_at)
                )
            ).all():
                members.setdefault(trip_id, []).append({"id": uid, "name": name, "role": role})
        # The family live location is shared with the family only, so it is never returned here.
        return [
            {
                "id": t.id,
                "title": t.title,
                "owner_id": t.user_id,
                "owner_name": owner,
                "region": region,
                "start_label": t.start_label,
                "start_date": t.start_date,
                "days": t.days,
                "status": t.status,
                "version": t.current_version_no,
                "stops": [n for n, _ in stops.get(t.id, [])],
                "travel_minutes": sum(s for _, s in stops.get(t.id, [])) // 60,
                "members": members.get(t.id, []),
                "created_at": t.created_at,
                "updated_at": t.updated_at,
            }
            for t, owner, region in rows
        ]

    async def _bookings(self) -> list[dict]:
        rows = (
            await self.s.execute(
                select(Booking, User.full_name, User.email, Guide.full_name, Experience.title)
                .join(User, User.id == Booking.user_id)
                .outerjoin(Guide, Guide.id == Booking.guide_id)
                .outerjoin(Experience, Experience.id == Booking.experience_id)
                .order_by(Booking.created_at.desc())
                .limit(ROW_LIMIT)
            )
        ).all()
        return [
            {
                "id": b.id,
                "booking_code": b.booking_code,
                "booking_type": b.booking_type,
                "item_title": guide or experience,
                "user_id": b.user_id,
                "user_name": name,
                "user_email": email,
                "total_pkr": b.total_pkr,
                "status": b.status,
                "created_at": b.created_at,
            }
            for b, name, email, guide, experience in rows
        ]

    async def _audit_logs(self) -> list[dict]:
        rows = (
            await self.s.execute(
                select(AuditLog, User.email, User.role)
                .outerjoin(User, User.id == AuditLog.actor_id)
                .order_by(AuditLog.created_at.desc())
                .limit(ROW_LIMIT)
            )
        ).all()
        return [
            {
                "id": a.id,
                "actor_id": a.actor_id,
                "actor_email": email,
                "actor_role": role,
                "action": a.action,
                "entity": a.entity,
                "entity_id": a.entity_id,
                "diff": a.diff,
                "created_at": a.created_at,
            }
            for a, email, role in rows
        ]

    # ----------------------------------------------------------------- records
    async def _merge_record(self, actor_id: uuid.UUID, kind: str, key: str, data: dict) -> None:
        """Atomic: two moderators editing different fields never overwrite each other."""
        if not data:
            return
        stmt = insert(AdminRecord).values(kind=kind, key=key, data=data, updated_by=actor_id)
        await self.s.execute(
            stmt.on_conflict_do_update(
                index_elements=[AdminRecord.kind, AdminRecord.key],
                set_={
                    "data": AdminRecord.data.op("||")(stmt.excluded.data),
                    "updated_by": actor_id,
                    "updated_at": func.now(),
                },
            )
        )

    async def put_record(self, actor: User, kind: str, key: str, data: dict) -> None:
        if kind in ADMIN_KINDS:
            if actor.role != UserRole.ADMIN:
                raise ForbiddenError("Insufficient role")
        elif kind not in MODERATOR_KINDS:
            raise NotFoundError("Unknown record kind", code="unknown_record_kind")
        await self._merge_record(actor.id, kind, key, data)
        if kind not in UNAUDITED_KINDS:
            await self.audit.log(actor.id, f"{kind}.save", kind, None, {"key": key, **data})

    # ------------------------------------------------------------------ places
    async def _region_at(self, lat: float, lng: float) -> uuid.UUID:
        point = func.ST_SetSRID(func.ST_MakePoint(lng, lat), 4326)
        rid = await self.s.scalar(
            select(Region.id).where(Region.is_active, func.ST_Contains(Region.bbox, point)).limit(1)
        )
        if rid is None:
            names = (await self.s.scalars(select(Region.name).order_by(Region.name))).all()
            raise DomainValidationError(
                f"This location is outside the regions the app covers ({', '.join(names)})",
                code="outside_regions",
            )
        return rid

    @staticmethod
    def _set_photo(place: Place, url: str) -> None:
        if place.photos and place.photos[0].url == url:
            return
        place.photos = [PlacePhoto(url=url, source="admin")]

    async def create_place(self, actor_id: uuid.UUID, data: PanelPlaceCreate) -> uuid.UUID:
        fields = data.model_dump(exclude={"id", "lat", "lng", "photo_url", "extras"}, exclude_none=True)
        place = Place(
            id=data.id or uuid7(),
            **{"verification_status": VerificationStatus.PENDING, **fields},
            region_id=await self._region_at(data.lat, data.lng),
            slug=slugify(data.name),
            location=wkt_point(data.lat, data.lng),
            source=PlaceSource.ADMIN,
        )
        if data.photo_url:
            self._set_photo(place, data.photo_url)
        self.s.add(place)
        await self.s.flush()
        await self._merge_record(actor_id, "place", str(place.id), data.extras)
        await self.audit.log(actor_id, "place.create", "place", place.id, self._diff(data))
        return place.id

    async def update_place(self, actor_id: uuid.UUID, place_id: uuid.UUID, data: PanelPlacePatch) -> None:
        place = await self.s.get(Place, place_id)
        if place is None or not place.is_active:
            raise NotFoundError("Place not found", code="place_not_found")
        if data.lat is not None and data.lng is not None:
            place.region_id = await self._region_at(data.lat, data.lng)
            place.location = wkt_point(data.lat, data.lng)
        if data.name and data.name != place.name and place.name not in {a.alias for a in place.aliases}:
            # Search still finds the old name, and the seed script does not add the place again.
            place.aliases.append(PlaceAlias(alias=place.name))
        fields = data.model_dump(
            exclude={"lat", "lng", "photo_url", "extras"}, exclude_unset=True, exclude_none=True
        )
        for k, v in fields.items():
            setattr(place, k, v)
        if data.photo_url:
            self._set_photo(place, data.photo_url)
        await self.s.flush()
        await self._merge_record(actor_id, "place", str(place_id), data.extras)
        await self.audit.log(actor_id, "place.update", "place", place_id, self._diff(data))

    @staticmethod
    def _diff(data: PanelPlacePatch) -> dict:
        return data.model_dump(mode="json", exclude_unset=True)

    # ----------------------------------------------------------------- hazards
    async def create_hazard(self, actor_id: uuid.UUID, data: PanelHazardCreate) -> uuid.UUID:
        alert = await HazardService(self.s).create(actor_id, data.hazard, data.id)
        await self._merge_record(actor_id, "hazard", str(alert.id), data.extras)
        return alert.id

    async def patch_hazard(self, actor_id: uuid.UUID, alert_id: uuid.UUID, data: PanelHazardPatch) -> None:
        alert = await self.s.get(HazardAlert, alert_id)
        if alert is None:
            raise NotFoundError("Alert not found", code="alert_not_found")
        now = datetime.now(UTC)
        if data.active:
            end = data.valid_to
            alert.valid_to = end if end and end > now else now + timedelta(hours=24)
        else:
            alert.valid_to = now
        await self._merge_record(actor_id, "hazard", str(alert_id), data.extras)
        await self.audit.log(
            actor_id,
            "hazard.activate" if data.active else "hazard.expire",
            "hazard_alert",
            alert_id,
            {"title": alert.title, **data.model_dump(mode="json", exclude_unset=True)},
        )

    # ----------------------------------------------------------------- reviews
    async def patch_review(self, actor_id: uuid.UUID, review_id: uuid.UUID, data: PanelReviewPatch) -> None:
        review = await self.s.get(Review, review_id)
        if review is None:
            raise NotFoundError("Review not found", code="review_not_found")
        review.is_hidden = data.hidden
        await self._merge_record(actor_id, "review", str(review_id), data.extras)
        await self.audit.log(actor_id, "review.moderate", "review", review_id, data.model_dump(mode="json"))

    # ------------------------------------------------------------------- staff
    async def add_staff(self, actor_id: uuid.UUID, email: str, role: UserRole) -> None:
        """Gives a role to an existing account; passwords are only ever set by their owner."""
        if role not in STAFF_ROLES:
            raise DomainValidationError("Choose the moderator or admin role", code="staff_role_required")
        user = await self.s.scalar(select(User).where(User.email == email.strip()))
        if user is None:
            raise NotFoundError(
                "No account with this email. Ask them to register in the app first.", code="user_not_found"
            )
        if user.id == actor_id:
            raise ForbiddenError("Admins cannot change their own role or status", code="self_modification")
        user.role = role
        await self.audit.log(
            actor_id, "staff.add", "user", user.id, {"email": user.email, "role": role.value}
        )
