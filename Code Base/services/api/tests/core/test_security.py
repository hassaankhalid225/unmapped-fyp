import pytest

from app.core.errors import UnauthorizedError
from app.core.security import (
    create_access_token,
    decode_access_token,
    hash_author_handle,
    hash_password,
    verify_password,
)
from app.db.ids import uuid7


def test_password_roundtrip():
    h = hash_password("secret123")
    assert verify_password("secret123", h)
    assert not verify_password("wrong", h)
    assert not verify_password("x", "not-a-hash")


def test_access_token_roundtrip():
    tok = create_access_token("abc", "traveller")
    assert decode_access_token(tok)["sub"] == "abc"
    with pytest.raises(UnauthorizedError):
        decode_access_token(tok + "x")


def test_author_hash_is_stable_and_case_insensitive():
    assert hash_author_handle("@Ali") == hash_author_handle("@ali")
    assert len(hash_author_handle("x")) == 64


def test_uuid7_sortable_and_versioned():
    a, b = uuid7(), uuid7()
    assert a.version == 7 and b.version == 7
    assert str(a)[:8] <= str(b)[:8]
