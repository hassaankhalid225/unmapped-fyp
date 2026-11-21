"""POST /auth/google must answer a bad token with 401, never a 500."""

from __future__ import annotations

import pytest
from google.auth.exceptions import TransportError

from app.core.errors import UnauthorizedError
from app.modules.auth.service import AuthService


def test_requests_transport_is_installed():
    # verify_oauth2_token needs it; without it every Google sign-in crashed with a 500.
    from google.auth.transport import requests as g_requests

    assert g_requests.Request()


@pytest.mark.parametrize("error", [ValueError("bad signature"), TransportError("certs unreachable")])
async def test_bad_google_token_is_401(monkeypatch, error):
    def boom(*_a, **_k):
        raise error

    monkeypatch.setattr("google.oauth2.id_token.verify_oauth2_token", boom)
    with pytest.raises(UnauthorizedError) as exc:
        await AuthService(users=None).google("abc.def.ghi")  # type: ignore[arg-type]
    assert exc.value.code == "invalid_google_token"


async def test_unverified_google_email_is_401(monkeypatch):
    monkeypatch.setattr(
        "google.oauth2.id_token.verify_oauth2_token",
        lambda *_a, **_k: {"sub": "1", "email": "a@b.c", "email_verified": False},
    )
    with pytest.raises(UnauthorizedError):
        await AuthService(users=None).google("t")  # type: ignore[arg-type]
