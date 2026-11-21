from __future__ import annotations

import uuid
from datetime import date

import pytest
from pydantic import ValidationError

from app.core.config import Settings
from app.core.enums import BookingType
from app.main import app
from app.modules.auth.schemas import ResetPasswordIn
from app.modules.bookings.schemas import BookingCreate
from app.modules.social.schemas import FamilyShareCreate
from app.modules.users.service import _explorer_tier

_GOOGLE_ENV = (
    "GOOGLE_CLIENT_IDS",
    "GOOGLE_WEB_CLIENT_ID",
    "GOOGLE_ANDROID_CLIENT_ID",
    "GOOGLE_IOS_CLIENT_ID",
    "CORS_ORIGINS",
)


def test_settings_google_client_ids_parsing(monkeypatch):
    # Isolate from the developer's .env file and shell environment.
    for var in _GOOGLE_ENV:
        monkeypatch.delenv(var, raising=False)

    s1 = Settings(
        _env_file=None,
        google_client_ids="web-id.apps.googleusercontent.com, android-id.apps.googleusercontent.com",
        google_ios_client_id="ios-id.apps.googleusercontent.com",
    )
    assert s1.effective_google_client_ids == [
        "web-id.apps.googleusercontent.com",
        "android-id.apps.googleusercontent.com",
        "ios-id.apps.googleusercontent.com",
    ]

    s2 = Settings(
        _env_file=None,
        google_web_client_id="web-only.apps.googleusercontent.com",
        cors_origins="https://admin.unmapped.pk,http://localhost:3000",
    )
    assert s2.effective_google_client_ids == ["web-only.apps.googleusercontent.com"]
    assert s2.cors_origins == ["https://admin.unmapped.pk", "http://localhost:3000"]


def test_booking_create_validation():
    with pytest.raises(ValidationError):
        BookingCreate(booking_type=BookingType.GUIDE, start_date=date(2027, 7, 1))

    with pytest.raises(ValidationError):
        BookingCreate(booking_type=BookingType.EXPERIENCE, start_date=date(2027, 7, 1))

    b = BookingCreate(
        booking_type=BookingType.GUIDE,
        guide_id=uuid.uuid4(),
        start_date=date(2027, 7, 1),
        days=3,
        guests=2,
    )
    assert b.days == 3


def test_family_share_duration_bounds():
    ok = FamilyShareCreate(recipient_label="Baba", duration_hours=24)
    assert ok.duration_hours == 24
    with pytest.raises(ValidationError):
        FamilyShareCreate(recipient_label="Baba", duration_hours=200)


def test_reset_password_strength():
    with pytest.raises(ValidationError):
        ResetPasswordIn(token="123456", new_password="weak")
    ok = ResetPasswordIn(token="123456", new_password="StrongPassword1")
    assert ok.token == "123456"


def test_explorer_tier_thresholds():
    assert _explorer_tier(0, 0) == "Trailblazer"
    assert _explorer_tier(3, 0) == "Silver Explorer"
    assert _explorer_tier(4, 2) == "Gold Explorer"
    assert _explorer_tier(10, 3) == "Platinum Explorer"


def test_all_full_stack_routes_registered():
    schema = app.openapi()
    paths = set(schema["paths"].keys())
    expected = {
        "/health",
        "/api/v1/auth/register",
        "/api/v1/auth/login",
        "/api/v1/auth/google",
        "/api/v1/auth/forgot-password",
        "/api/v1/auth/reset-password",
        "/api/v1/users/me/saved-places",
        "/api/v1/users/me/saved-places/{place_id}",
        "/api/v1/users/me/checkins",
        "/api/v1/guides",
        "/api/v1/experiences",
        "/api/v1/bookings",
        "/api/v1/trips/{trip_id}/shares",
        "/api/v1/trips/shares/{share_code}",
        "/api/v1/trips/shares/{share_code}/ping",
        "/api/v1/trips/{trip_id}/invite",
        "/api/v1/trips/join/{invite_code}",
        "/api/v1/trips/{trip_id}/members",
        "/api/v1/trips/{trip_id}/photos",
        "/api/v1/notifications",
        "/api/v1/admin/stats",
        "/api/v1/admin/analytics",
        "/api/v1/admin/bookings",
    }
    missing = expected - paths
    assert not missing, f"Missing routes: {missing}"
