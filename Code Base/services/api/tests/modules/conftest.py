"""Unit-level fixtures: an ASGI client with DB/auth dependencies overridden (no Postgres needed)."""

from __future__ import annotations

import uuid
from types import SimpleNamespace

import pytest
from httpx import ASGITransport, AsyncClient

from app.api.deps import get_current_user
from app.core.enums import UserRole
from app.core.rate_limit import limiter
from app.db.session import get_session
from app.main import app


class FakeSession:
    """Just enough of AsyncSession for services whose repositories are monkeypatched."""

    def __init__(self) -> None:
        self.objects: dict[tuple[type, uuid.UUID], object] = {}
        self.scalar_results: list[object] = []
        self.committed = False
        self.deleted: list[object] = []

    async def get(self, model, key):
        return self.objects.get((model, key))

    async def scalar(self, _stmt):
        return self.scalar_results.pop(0) if self.scalar_results else None

    async def flush(self) -> None:
        return None

    async def commit(self) -> None:
        self.committed = True

    async def rollback(self) -> None:
        return None

    async def delete(self, obj) -> None:
        self.deleted.append(obj)

    def add(self, _obj) -> None:
        return None


def make_user(role: UserRole = UserRole.TRAVELLER, **kw) -> SimpleNamespace:
    return SimpleNamespace(
        id=kw.pop("id", uuid.uuid4()),
        email=kw.pop("email", "t@example.com"),
        full_name=kw.pop("full_name", "Test User"),
        avatar_url=None,
        home_city=None,
        role=role,
        is_active=True,
        preferences=kw.pop("preferences", None),
        **kw,
    )


@pytest.fixture(autouse=True)
def _reset_rate_limits():
    limiter.reset()
    yield
    limiter.reset()


@pytest.fixture
def fake_session() -> FakeSession:
    return FakeSession()


@pytest.fixture
def user() -> SimpleNamespace:
    return make_user()


@pytest.fixture
async def client(fake_session, user):
    async def _session():
        yield fake_session

    app.dependency_overrides[get_session] = _session
    app.dependency_overrides[get_current_user] = lambda: user
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as c:
        yield c
    app.dependency_overrides.clear()


@pytest.fixture
async def anon_client(fake_session):
    async def _session():
        yield fake_session

    app.dependency_overrides[get_session] = _session
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as c:
        yield c
    app.dependency_overrides.clear()
