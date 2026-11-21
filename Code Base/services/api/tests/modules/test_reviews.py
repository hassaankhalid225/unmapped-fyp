"""GET /places/{id}/reviews — paginated, verified places only, hashed author ids."""

from __future__ import annotations

import uuid
from datetime import UTC, datetime
from types import SimpleNamespace

import pytest

from app.core.errors import DomainValidationError, NotFoundError
from app.core.security import public_author_id
from app.db.ids import uuid7
from app.modules.places.repository import PlaceRepository
from app.modules.verification.repository import VerificationRepository
from app.modules.verification.service import DELETED_AUTHOR_NAME, VerificationService, first_name

PLACE = uuid.uuid4()


def _review(user_id: uuid.UUID | None, rating: int = 5) -> SimpleNamespace:
    return SimpleNamespace(
        id=uuid7(),
        place_id=PLACE,
        user_id=user_id,
        rating=rating,
        body="Lovely",
        created_at=datetime.now(UTC),
    )


@pytest.fixture
def reviews_db(monkeypatch):
    """Three reviews, newest first, one by a deleted account."""
    u1, u2 = uuid.uuid4(), uuid.uuid4()
    rows = [(_review(u1), "Ayesha Khan"), (_review(None, 3), None), (_review(u2, 4), "Bilal")]
    rows.reverse()  # uuid7 ascending -> newest first after reverse
    calls: dict = {}

    async def visible(self, place_id):
        return place_id == PLACE

    async def list_reviews(self, place_id, limit, before_id):
        calls["args"] = (place_id, limit, before_id)
        return rows[: limit + 1]

    monkeypatch.setattr(PlaceRepository, "is_visible", visible)
    monkeypatch.setattr(VerificationRepository, "list_reviews", list_reviews)
    return SimpleNamespace(rows=rows, calls=calls, users=(u1, u2))


async def test_reviews_page_hides_raw_user_ids(reviews_db, fake_session):
    page = await VerificationService(fake_session).list_reviews(PLACE, 2, None)
    assert len(page.items) == 2
    assert page.next_cursor == str(page.items[-1].id)
    raw_ids = {str(u) for u in reviews_db.users}
    for item in page.items:
        dumped = item.model_dump_json()
        assert not any(rid in dumped for rid in raw_ids), "raw user id leaked"
    first = page.items[0]
    assert first.author_name == "Bilal"
    assert first.author_id == public_author_id(str(reviews_db.users[1]))
    assert page.items[1].author_id is None
    assert page.items[1].author_name == DELETED_AUTHOR_NAME


async def test_reviews_last_page_has_no_cursor(reviews_db, fake_session):
    page = await VerificationService(fake_session).list_reviews(PLACE, 10, None)
    assert len(page.items) == 3 and page.next_cursor is None
    assert page.items[2].author_name == "Ayesha"  # first name only


async def test_reviews_cursor_is_forwarded(reviews_db, fake_session):
    cur = uuid7()
    await VerificationService(fake_session).list_reviews(PLACE, 5, str(cur))
    assert reviews_db.calls["args"] == (PLACE, 5, cur)


async def test_reviews_unverified_place_is_404(reviews_db, fake_session):
    with pytest.raises(NotFoundError):
        await VerificationService(fake_session).list_reviews(uuid.uuid4(), 5, None)


async def test_reviews_bad_cursor(reviews_db, fake_session):
    with pytest.raises(DomainValidationError):
        await VerificationService(fake_session).list_reviews(PLACE, 5, "not-a-uuid")


async def test_reviews_route(reviews_db, anon_client):
    r = await anon_client.get(f"/api/v1/places/{PLACE}/reviews", params={"limit": 2})
    assert r.status_code == 200, r.text
    body = r.json()
    assert set(body) == {"items", "next_cursor"}
    assert {"id", "rating", "body", "author_id", "author_name", "created_at"} <= set(body["items"][0])

    r = await anon_client.get(f"/api/v1/places/{uuid.uuid4()}/reviews")
    assert r.status_code == 404
    assert r.headers["content-type"].startswith("application/problem+json")

    r = await anon_client.get(f"/api/v1/places/{PLACE}/reviews", params={"limit": 1000})
    assert r.status_code == 422  # page size is capped

    r = await anon_client.get(f"/api/v1/places/{PLACE}/reviews", params={"cursor": "zzz"})
    assert r.status_code == 422 and r.json()["code"] == "bad_cursor"


def test_first_name():
    assert first_name("Hassaan Ahmed Khan") == "Hassaan"
    assert first_name("  ") == DELETED_AUTHOR_NAME
    assert first_name(None) == DELETED_AUTHOR_NAME


def test_public_author_id_is_stable_and_opaque():
    uid = str(uuid.uuid4())
    assert public_author_id(uid) == public_author_id(uid)
    assert public_author_id(uid) != public_author_id(str(uuid.uuid4()))
    assert uid.replace("-", "")[:16] != public_author_id(uid)
    assert len(public_author_id(uid)) == 16
