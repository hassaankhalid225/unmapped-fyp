"""Production hardening: errors, headers, limits, readiness, rate limiting, validation helpers."""

from __future__ import annotations

import uuid

import pytest
from fastapi import FastAPI
from httpx import ASGITransport, AsyncClient
from pydantic import BaseModel, ValidationError

import app.main as main_mod
from app.core.config import settings
from app.core.errors import DomainValidationError, register_error_handlers
from app.core.logging import safe_request_id
from app.core.middleware import BodySizeLimitMiddleware
from app.core.rate_limit import rate_limit_key
from app.core.security import create_access_token
from app.core.validation import SafeUrl, decode_cursor, like_pattern
from app.modules.auth.service import AuthService


# ---------------------------------------------------------------- problem+json
async def test_unknown_route_is_problem_json(anon_client):
    r = await anon_client.get("/api/v1/does-not-exist")
    assert r.status_code == 404
    assert r.headers["content-type"].startswith("application/problem+json")
    assert r.json()["code"] == "not_found" and r.json()["request_id"]


async def test_method_not_allowed_is_problem_json(anon_client):
    r = await anon_client.put("/health")
    assert r.status_code == 405 and r.json()["code"] == "method_not_allowed"


async def test_validation_error_is_problem_json(anon_client):
    r = await anon_client.get("/api/v1/places/nearby", params={"lat": 0, "lng": 0})
    assert r.status_code == 422  # outside Pakistan bounds
    body = r.json()
    assert body["code"] == "validation_error" and body["errors"]


async def test_unhandled_exception_hides_internals():
    mini = FastAPI()
    register_error_handlers(mini)

    @mini.get("/boom")
    async def boom():
        raise RuntimeError("secret database password in message")

    async with AsyncClient(
        transport=ASGITransport(app=mini, raise_app_exceptions=False), base_url="http://t"
    ) as c:
        r = await c.get("/boom")
    assert r.status_code == 500
    assert r.json()["code"] == "internal_error"
    assert "secret" not in r.text


# ---------------------------------------------------------------- headers & ids
async def test_security_headers(anon_client):
    r = await anon_client.get("/health")
    assert r.headers["x-content-type-options"] == "nosniff"
    assert r.headers["x-frame-options"] == "DENY"
    assert r.headers["referrer-policy"] == "no-referrer"
    assert "default-src 'none'" in r.headers["content-security-policy"]
    r = await anon_client.get("/health", headers={"Authorization": "Bearer x"})
    assert r.headers["cache-control"] == "no-store"


async def test_request_id_is_sanitised(anon_client):
    r = await anon_client.get("/health", headers={"X-Request-ID": "abc-123"})
    assert r.headers["x-request-id"] == "abc-123"
    r = await anon_client.get("/health", headers={"X-Request-ID": "bad id\r\ninjected"})
    assert r.headers["x-request-id"] != "bad id\r\ninjected"
    assert safe_request_id("x" * 65) != "x" * 65


async def test_cors_preflight_uses_settings(anon_client):
    origin = settings.cors_origins[0] if settings.cors_origins else "http://localhost:3000"
    r = await anon_client.options(
        "/api/v1/places",
        headers={"Origin": origin, "Access-Control-Request-Method": "GET"},
    )
    if settings.cors_origins:
        assert r.headers.get("access-control-allow-origin") == origin
    r = await anon_client.options(
        "/api/v1/places",
        headers={"Origin": "https://evil.example", "Access-Control-Request-Method": "GET"},
    )
    assert r.headers.get("access-control-allow-origin") != "https://evil.example"


# ------------------------------------------------------------------ body limit
async def test_body_size_limit():
    mini = FastAPI()

    @mini.post("/echo")
    async def echo(data: dict) -> dict:
        return data

    mini.add_middleware(BodySizeLimitMiddleware, max_bytes=100)
    async with AsyncClient(transport=ASGITransport(app=mini), base_url="http://t") as c:
        ok = await c.post("/echo", json={"a": 1})
        assert ok.status_code == 200
        big = await c.post("/echo", json={"a": "x" * 500})
    assert big.status_code == 413
    assert big.json()["code"] == "payload_too_large"


# -------------------------------------------------------------- health/ready
async def test_health_and_ready(anon_client, monkeypatch):
    assert (await anon_client.get("/health")).json() == {"status": "ok"}

    async def down() -> str:
        return "error: ConnectionRefusedError"

    async def up() -> str:
        return "ok"

    monkeypatch.setattr(main_mod, "_check_db", down)
    monkeypatch.setattr(main_mod, "_check_redis", up)
    r = await anon_client.get("/ready")
    assert r.status_code == 503 and r.json()["status"] == "degraded" and r.json()["redis"] == "ok"

    monkeypatch.setattr(main_mod, "_check_db", up)
    r = await anon_client.get("/ready")
    assert r.status_code == 200 and r.json() == {"status": "ok", "db": "ok", "redis": "ok"}


# --------------------------------------------------------------- rate limiting
async def test_auth_endpoints_are_rate_limited(anon_client, monkeypatch):
    from app.core.errors import UnauthorizedError

    async def fake_login(self, data, ua=None):
        raise UnauthorizedError("Invalid email or password", code="invalid_credentials")

    monkeypatch.setattr(AuthService, "login", fake_login)
    limit = int(settings.rate_limit_auth.split("/")[0])
    body = {"email": "x@example.com", "password": "whatever1"}
    for _ in range(limit):
        assert (await anon_client.post("/api/v1/auth/login", json=body)).status_code == 401
    r = await anon_client.post("/api/v1/auth/login", json=body)
    assert r.status_code == 429
    assert r.headers["content-type"].startswith("application/problem+json")
    assert r.json()["code"] == "rate_limited"
    assert int(r.headers["retry-after"]) > 0


async def test_refresh_and_logout_are_rate_limited(anon_client, monkeypatch):
    async def fake_logout(self, raw):
        return None

    monkeypatch.setattr(AuthService, "logout", fake_logout)
    limit = int(settings.rate_limit_auth.split("/")[0])
    body = {"refresh_token": "x" * 20}
    codes = [(await anon_client.post("/api/v1/auth/logout", json=body)).status_code for _ in range(limit + 1)]
    assert codes[:limit] == [204] * limit and codes[-1] == 429


def test_rate_limit_key_prefers_user():
    from starlette.requests import Request

    def req(headers: dict[str, str]) -> Request:
        return Request(
            {
                "type": "http",
                "headers": [(k.lower().encode(), v.encode()) for k, v in headers.items()],
                "client": ("1.2.3.4", 1234),
            }
        )

    uid = str(uuid.uuid4())
    tok = create_access_token(uid, "traveller")
    assert rate_limit_key(req({"Authorization": f"Bearer {tok}"})) == f"user:{uid}"
    assert rate_limit_key(req({"Authorization": "Bearer garbage"})) == "ip:1.2.3.4"
    assert rate_limit_key(req({})) == "ip:1.2.3.4"


# ------------------------------------------------------------------ helpers
def test_decode_cursor():
    u = uuid.uuid4()
    assert decode_cursor(str(u)) == u
    assert decode_cursor(None) is None and decode_cursor("") is None
    with pytest.raises(DomainValidationError):
        decode_cursor("../etc")


def test_like_pattern_escapes_wildcards():
    assert like_pattern("50%_off") == "%50\\%\\_off%"
    assert like_pattern("a\\b") == "%a\\\\b%"


def test_safe_url():
    class M(BaseModel):
        url: SafeUrl

    assert M(url="https://x.pk/a.jpg").url == "https://x.pk/a.jpg"
    for bad in ("javascript:alert(1)", "DATA:text/html,x", "", "h" * 3000):
        with pytest.raises(ValidationError):
            M(url=bad)


def test_cors_wildcard_rejected_in_production(monkeypatch):
    from app.core.config import Settings

    monkeypatch.delenv("CORS_ORIGINS", raising=False)
    with pytest.raises(ValidationError):
        Settings(
            _env_file=None,
            environment="production",
            jwt_secret="x" * 40,
            hash_salt="real-salt-value",
            cors_origins="*",
        )
