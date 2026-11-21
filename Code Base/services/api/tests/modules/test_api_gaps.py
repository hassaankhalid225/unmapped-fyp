"""Endpoints added to close spec/mobile gaps, plus authz and safety rules on existing ones."""

from __future__ import annotations

import uuid
from datetime import UTC, date, datetime, timedelta
from types import SimpleNamespace

import pytest
from pydantic import ValidationError

from app.core.enums import (
    BookingStatus,
    BookingType,
    GroupRole,
    PlaceCategory,
    SafetyTier,
    TripStatus,
    UserRole,
)
from app.core.errors import ForbiddenError, NotFoundError, UnauthorizedError
from app.main import app
from app.modules.admin import router as admin_router
from app.modules.admin.schemas import AdminUserPatch
from app.modules.auth.schemas import GoogleIn, LoginIn, RefreshIn
from app.modules.auth.service import AuthService
from app.modules.bookings.models import Booking
from app.modules.bookings.repository import BookingRepository
from app.modules.bookings.schemas import BookingCreate
from app.modules.bookings.service import BookingService
from app.modules.hazards.router import parse_bbox
from app.modules.hazards.schemas import HazardIn
from app.modules.places.repository import PlaceRepository
from app.modules.places.schemas import PlaceSummary
from app.modules.places.service import PlaceService
from app.modules.social.models import TripMember
from app.modules.social.service import SocialService
from app.modules.trips.models import Trip
from app.modules.trips.schemas import RerouteRequest, StopOut, TripCreate
from app.modules.trips.service import drop_blocked_stops
from app.modules.users.models import User
from app.modules.users.repository import UserRepository
from app.modules.users.schemas import PreferencesOut
from app.modules.users.service import UserService
from app.modules.verification.schemas import ApproveIn, CheckInIn

from .conftest import make_user

API = "/api/v1"

# Every (method, path) the mobile app calls — mirrors apps/mobile/lib/core/constants/api_endpoints.dart.
MOBILE_ENDPOINTS = {
    ("POST", "/auth/register"),
    ("POST", "/auth/login"),
    ("POST", "/auth/google"),
    ("POST", "/auth/refresh"),
    ("POST", "/auth/logout"),
    ("POST", "/auth/forgot-password"),
    ("POST", "/auth/reset-password"),
    ("GET", "/users/me"),
    ("PATCH", "/users/me"),
    ("GET", "/users/me/preferences"),
    ("PUT", "/users/me/preferences"),
    ("GET", "/users/me/saved-places"),
    ("POST", "/users/me/saved-places"),
    ("POST", "/users/me/saved-places/{place_id}"),
    ("DELETE", "/users/me/saved-places/{place_id}"),
    ("GET", "/users/me/checkins"),
    ("GET", "/regions"),
    ("GET", "/places"),
    ("GET", "/places/nearby"),
    ("POST", "/places/submissions"),
    ("GET", "/places/submissions/mine"),
    ("GET", "/places/{place_id}"),
    ("POST", "/places/{place_id}/checkins"),
    ("GET", "/places/{place_id}/reviews"),
    ("POST", "/places/{place_id}/reviews"),
    ("POST", "/trips"),
    ("GET", "/trips"),
    ("GET", "/trips/{trip_id}"),
    ("PATCH", "/trips/{trip_id}"),
    ("DELETE", "/trips/{trip_id}"),
    ("POST", "/trips/{trip_id}/reroute"),
    ("GET", "/trips/{trip_id}/versions"),
    ("POST", "/trips/{trip_id}/versions/{version_no}/restore"),
    ("GET", "/trips/{trip_id}/offline-bundle"),
    ("POST", "/trips/{trip_id}/shares"),
    ("GET", "/trips/{trip_id}/shares"),
    ("DELETE", "/trips/{trip_id}/shares/{share_id}"),
    ("GET", "/trips/shares/{share_code}"),
    ("POST", "/trips/shares/{share_code}/ping"),
    ("POST", "/trips/{trip_id}/invite"),
    ("POST", "/trips/join/{invite_code}"),
    ("GET", "/trips/{trip_id}/members"),
    ("GET", "/trips/{trip_id}/photos"),
    ("POST", "/trips/{trip_id}/photos"),
    ("GET", "/notifications"),
    ("POST", "/notifications/{notification_id}/read"),
    ("PATCH", "/notifications/{notification_id}/read"),
    ("POST", "/notifications/read-all"),
    ("GET", "/guides"),
    ("GET", "/guides/{guide_id}"),
    ("GET", "/experiences"),
    ("GET", "/experiences/{experience_id}"),
    ("POST", "/bookings"),
    ("GET", "/bookings"),
    ("GET", "/bookings/{booking_id}"),
    ("PATCH", "/bookings/{booking_id}/cancel"),
    ("GET", "/hazards/active"),
    ("POST", "/hazards/classify-text"),
    ("GET", "/hazards/replay-benchmark"),
    ("GET", "/weather/daily"),
}


def test_every_mobile_endpoint_is_routed():
    routed = {
        (method.upper(), path.removeprefix(API))
        for path, ops in app.openapi()["paths"].items()
        for method in ops
    }
    missing = MOBILE_ENDPOINTS - routed
    assert not missing, f"Missing routes: {sorted(missing)}"


# ------------------------------------------------------------------- places
async def test_place_detail_never_returns_unverified(monkeypatch, fake_session):
    async def none(self, place_id):
        return None

    async def must_not_be_called(self, place_id):
        raise AssertionError("public detail must use get_visible")

    monkeypatch.setattr(PlaceRepository, "get_visible", none)
    monkeypatch.setattr(PlaceRepository, "get", must_not_be_called)
    with pytest.raises(NotFoundError):
        await PlaceService(fake_session).detail(uuid.uuid4())


async def test_saving_unverified_place_is_404(monkeypatch, fake_session):
    async def none(self, place_id):
        return None

    monkeypatch.setattr(PlaceRepository, "get_visible", none)
    with pytest.raises(NotFoundError):
        await UserService(UserRepository(fake_session)).save_place(uuid.uuid4(), uuid.uuid4())


def test_checkin_and_approve_coordinates_bounded():
    with pytest.raises(ValidationError):
        CheckInIn(lat=51.5, lng=-0.1)  # London
    with pytest.raises(ValidationError):
        CheckInIn(lat=34.8, lng=72.4, photo_url="javascript:alert(1)")
    with pytest.raises(ValidationError):
        ApproveIn(category=PlaceCategory.LAKE, best_months=[0, 13])
    assert ApproveIn(category=PlaceCategory.LAKE, best_months=[7, 6, 7]).best_months == [6, 7]


# -------------------------------------------------------------------- users
async def test_get_preferences_defaults(client):
    r = await client.get(f"{API}/users/me/preferences")
    assert r.status_code == 200
    assert r.json() == PreferencesOut().model_dump(mode="json")


async def test_save_place_with_body(client, monkeypatch):
    pid = uuid.uuid4()
    seen = {}

    async def fake_save(self, user_id, place_id):
        seen["place_id"] = place_id
        return PlaceSummary(
            id=place_id,
            name="Mahodand",
            category=PlaceCategory.LAKE,
            lat=35.7,
            lng=72.6,
            is_hidden=False,
            credibility=0.9,
            safety_tier=SafetyTier.A,
        )

    monkeypatch.setattr(UserService, "save_place", fake_save)
    r = await client.post(f"{API}/users/me/saved-places", json={"place_id": str(pid)})
    assert r.status_code == 201 and seen["place_id"] == pid
    assert (await client.post(f"{API}/users/me/saved-places", json={})).status_code == 422


# ----------------------------------------------------------------- bookings
def _booking(owner: uuid.UUID) -> Booking:
    return Booking(
        id=uuid.uuid4(),
        booking_code="UNM-20261122-ABC123",
        user_id=owner,
        region_id=uuid.uuid4(),
        booking_type=BookingType.GUIDE,
        guide_id=None,
        experience_id=None,
        start_date=date.today() + timedelta(days=3),
        guests=2,
        days=2,
        total_pkr=20000,
        commission_pkr=2000,
        status=BookingStatus.CONFIRMED,
        created_at=datetime.now(UTC),
    )


async def test_get_booking_owner_only(monkeypatch, fake_session):
    owner = uuid.uuid4()
    b = _booking(owner)

    async def get_booking(self, booking_id):
        return b if booking_id == b.id else None

    monkeypatch.setattr(BookingRepository, "get_booking", get_booking)
    fake_session.objects[(User, owner)] = SimpleNamespace(full_name="Owner")
    svc = BookingService(fake_session)
    out = await svc.get_user_booking(owner, b.id)
    assert out.booking_code == b.booking_code and out.total_pkr == 20000
    with pytest.raises(NotFoundError):
        await svc.get_user_booking(uuid.uuid4(), b.id)  # someone else's booking


async def test_get_booking_route(client, user, monkeypatch, fake_session):
    b = _booking(user.id)

    async def get_booking(self, booking_id):
        return b if booking_id == b.id else None

    monkeypatch.setattr(BookingRepository, "get_booking", get_booking)
    r = await client.get(f"{API}/bookings/{b.id}")
    assert r.status_code == 200 and r.json()["id"] == str(b.id)
    assert (await client.get(f"{API}/bookings/{uuid.uuid4()}")).status_code == 404


async def test_experience_lookup_by_id_or_slug(monkeypatch, fake_session):
    exp = SimpleNamespace(
        id=uuid.uuid4(),
        region_id=uuid.uuid4(),
        slug="swat-valley-3d",
        title="Swat Valley",
        subtitle=None,
        description=None,
        duration_days=3,
        price_pkr=24999,
        rating=4.8,
        review_count=10,
        category="Mountains",
        image_url=None,
        inclusions=[],
        highlights=[],
        is_featured=True,
        is_active=True,
    )

    async def by_id(self, exp_id):
        return exp if exp_id == exp.id else None

    async def by_slug(self, slug):
        return exp if slug == exp.slug else None

    monkeypatch.setattr(BookingRepository, "get_experience", by_id)
    monkeypatch.setattr(BookingRepository, "get_experience_by_slug", by_slug)
    svc = BookingService(fake_session)
    assert (await svc.get_experience(str(exp.id))).slug == exp.slug
    assert (await svc.get_experience("swat-valley-3d")).id == exp.id
    with pytest.raises(NotFoundError):
        await svc.get_experience("nope")


def test_booking_start_date_not_in_past():
    with pytest.raises(ValidationError):
        BookingCreate(booking_type=BookingType.GUIDE, guide_id=uuid.uuid4(), start_date=date(2020, 1, 1))


# -------------------------------------------------------------------- trips
def _stop(name: str) -> StopOut:
    now = datetime.now(UTC)
    return StopOut(
        place=PlaceSummary(
            id=uuid.uuid4(),
            name=name,
            category=PlaceCategory.VIEWPOINT,
            lat=34.8,
            lng=72.4,
            is_hidden=False,
            credibility=0.8,
            safety_tier=SafetyTier.B,
        ),
        arrive_at=now,
        depart_at=now,
        travel_seconds=0,
        travel_meters=0,
        locked=False,
    )


def test_hazards_override_planned_stops():
    a, b, c = _stop("Malam Jabba"), _stop("Shingrai Waterfall"), _stop("Fizagat")
    by_day = {0: [a, b], 1: [c]}
    kept, warnings = drop_blocked_stops(by_day, {b.place.id})
    assert kept == {0: [a], 1: [c]}
    assert len(warnings) == 1 and "Shingrai Waterfall" in warnings[0] and "Day 1" in warnings[0]
    assert drop_blocked_stops(by_day, set()) == (by_day, [])


def _trip_body(**kw) -> dict:
    body = {
        "region_slug": "swat-malam-jabba",
        "start": {"lat": 33.68, "lng": 73.05},
        "start_date": (date.today() + timedelta(days=10)).isoformat(),
        "days": 2,
    }
    return body | kw


def test_trip_create_seed_and_dates():
    assert TripCreate(**_trip_body(seed=42)).seed == 42
    assert TripCreate(**_trip_body()).seed is None
    with pytest.raises(ValidationError):
        TripCreate(**_trip_body(start_date="2020-01-01"))
    with pytest.raises(ValidationError):
        TripCreate(**_trip_body(start_date=(date.today() + timedelta(days=800)).isoformat()))
    with pytest.raises(ValidationError):
        TripCreate(**_trip_body(start={"lat": 0, "lng": 0}))


def test_reroute_request_bounds():
    with pytest.raises(ValidationError):
        RerouteRequest(excluded_place_ids=[uuid.uuid4() for _ in range(101)])
    with pytest.raises(ValidationError):
        RerouteRequest(scope="day", day_index=-1)


# ------------------------------------------------------------- social authz
def _trip(owner: uuid.UUID) -> Trip:
    return Trip(id=uuid.uuid4(), user_id=owner, title="Swat", status=TripStatus.PLANNED)


async def test_outsider_gets_404_not_403(fake_session):
    owner, outsider = uuid.uuid4(), uuid.uuid4()
    trip = _trip(owner)
    fake_session.objects[(Trip, trip.id)] = trip
    svc = SocialService(fake_session)
    with pytest.raises(NotFoundError):
        await svc._require_trip_owner(trip.id, outsider)
    with pytest.raises(NotFoundError):
        await svc._require_trip_access(trip.id, outsider)
    assert await svc._require_trip_owner(trip.id, owner) is trip


async def test_member_gets_403_on_owner_actions(fake_session):
    owner, member = uuid.uuid4(), uuid.uuid4()
    trip = _trip(owner)
    fake_session.objects[(Trip, trip.id)] = trip
    fake_session.scalar_results = [uuid.uuid4()]  # membership row exists
    with pytest.raises(ForbiddenError):
        await SocialService(fake_session)._require_trip_owner(trip.id, member)


async def test_remove_member_by_user_id(fake_session):
    owner, member_user = uuid.uuid4(), uuid.uuid4()
    trip = _trip(owner)
    fake_session.objects[(Trip, trip.id)] = trip
    row = TripMember(id=uuid.uuid4(), trip_id=trip.id, user_id=member_user, role=GroupRole.MEMBER)
    fake_session.scalar_results = [row]  # lookup by (trip_id, user_id)
    await SocialService(fake_session).remove_group_member(trip.id, member_user, owner)
    assert fake_session.deleted == [row]


async def test_notification_read_accepts_patch(client, monkeypatch):
    calls = []

    async def mark(self, user_id, nid):
        calls.append(nid)

    monkeypatch.setattr(SocialService, "mark_read", mark)
    nid = uuid.uuid4()
    assert (await client.patch(f"{API}/notifications/{nid}/read")).status_code == 204
    assert (await client.post(f"{API}/notifications/{nid}/read")).status_code == 204
    assert calls == [nid, nid]


# --------------------------------------------------------------------- auth
class _FakeUsers:
    def __init__(self, token):
        self.s = SimpleNamespace(commit=self._commit)
        self.token = token
        self.revoked_all: list[uuid.UUID] = []
        self.committed = False

    async def _commit(self):
        self.committed = True

    async def get_refresh(self, token_hash):
        return self.token

    async def revoke_all_refresh(self, user_id):
        self.revoked_all.append(user_id)


async def test_refresh_token_reuse_revokes_all_sessions():
    uid = uuid.uuid4()
    token = SimpleNamespace(
        user_id=uid,
        token_hash="h",
        revoked_at=datetime.now(UTC),
        expires_at=datetime.now(UTC) + timedelta(days=1),
    )
    users = _FakeUsers(token)
    with pytest.raises(UnauthorizedError):
        await AuthService(users).refresh("stolen-token-value")  # type: ignore[arg-type]
    assert users.revoked_all == [uid] and users.committed


def test_auth_input_bounds():
    with pytest.raises(ValidationError):
        LoginIn(email="a@b.pk", password="x" * 129)
    with pytest.raises(ValidationError):
        GoogleIn(id_token="x" * 5000)
    with pytest.raises(ValidationError):
        RefreshIn(refresh_token="x" * 300)


# -------------------------------------------------------------------- admin
async def test_admin_cannot_modify_self(fake_session):
    admin = make_user(UserRole.ADMIN)
    fake_session.objects[(User, admin.id)] = admin
    with pytest.raises(ForbiddenError):
        await admin_router.patch_user(admin.id, AdminUserPatch(is_active=False), admin, fake_session)


async def test_suspending_user_revokes_sessions(monkeypatch, fake_session):
    admin, target = make_user(UserRole.ADMIN), make_user(created_at=datetime.now(UTC))
    fake_session.objects[(User, target.id)] = target
    revoked = []

    async def revoke(self, user_id):
        revoked.append(user_id)

    async def no_audit(self, *a, **kw):
        return None

    monkeypatch.setattr(UserRepository, "revoke_all_refresh", revoke)
    monkeypatch.setattr(admin_router.AuditService, "log", no_audit)
    out = await admin_router.patch_user(target.id, AdminUserPatch(is_active=False), admin, fake_session)
    assert out.is_active is False and revoked == [target.id]


async def test_admin_routes_require_role(client):
    # `client` is authenticated as a traveller.
    for path in ("/admin/stats", "/admin/users", "/admin/candidates", "/admin/audit-logs"):
        r = await client.get(f"{API}{path}")
        assert r.status_code == 403, path


async def test_protected_routes_require_token(anon_client):
    for method, path in (("GET", "/users/me"), ("GET", "/bookings"), ("GET", "/notifications")):
        r = await anon_client.request(method, f"{API}{path}")
        assert r.status_code == 401 and r.json()["code"] == "missing_token"


# ------------------------------------------------------------------ hazards
def test_hazard_geometry_validation():
    base = {"type": "landslide", "severity": "danger", "title": "Slide at Shangla"}
    ok = HazardIn(**base, geometry={"type": "Point", "coordinates": [72.4, 34.8], "x": 1})
    assert ok.geometry == {"type": "Point", "coordinates": [72.4, 34.8]}
    for bad in (
        {"type": "Circle", "coordinates": [72.4, 34.8]},
        {"type": "Point", "coordinates": [999, 34.8]},
        {"type": "LineString", "coordinates": []},
        {"type": "Point", "coordinates": "72,34"},
    ):
        with pytest.raises(ValidationError):
            HazardIn(**base, geometry=bad)
    now = datetime.now(UTC)
    with pytest.raises(ValidationError):
        HazardIn(**base, geometry=ok.geometry, valid_from=now, valid_to=now - timedelta(hours=1))


def test_parse_bbox_validation():
    from app.core.errors import DomainValidationError

    assert parse_bbox("72.0,34.5,73.0,35.2") == (72.0, 34.5, 73.0, 35.2)
    for bad in ("1,2,3", "73,34,72,35", "nan,1,2,3", "0,0,200,10", "a,b,c,d"):
        with pytest.raises(DomainValidationError):
            parse_bbox(bad)
