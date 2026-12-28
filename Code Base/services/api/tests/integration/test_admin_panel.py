"""The admin panel writes to the tables the app reads (needs PostGIS)."""

from __future__ import annotations

import asyncio
import subprocess
import sys
import uuid

from tests.integration.test_api_flow import API
from tests.integration.test_api_flow import _admin as admin_headers

SWAT = {"lat": 34.80, "lng": 72.57}


async def register(client) -> tuple[dict[str, str], str]:
    email = f"p{uuid.uuid4().hex[:8]}@example.com"
    r = await client.post(
        f"{API}/auth/register", json={"full_name": "Panel User", "email": email, "password": "secret123"}
    )
    assert r.status_code == 201, r.text
    return {"Authorization": f"Bearer {r.json()['access_token']}"}, email


async def _staff_headers(client, admin, role):
    """A fresh account promoted from the panel."""
    headers, email = await register(client)
    r = await client.post(f"{API}/admin/panel/staff", json={"email": email, "role": role}, headers=admin)
    assert r.status_code == 204, r.text
    return headers, email


async def _state(client, headers):
    r = await client.get(f"{API}/admin/panel/state", headers=headers)
    assert r.status_code == 200, r.text
    return r.json()


async def test_panel_needs_staff_login(client):
    assert (await client.get(f"{API}/admin/panel/state")).status_code == 401
    traveller, _ = await register(client)
    assert (await client.get(f"{API}/admin/panel/state", headers=traveller)).status_code == 403


async def test_moderator_sees_no_personal_data(client):
    admin = await admin_headers(client)
    mod, _ = await _staff_headers(client, admin, "moderator")
    s = await _state(client, mod)
    assert s["places"] and s["me"]["role"] == "moderator"
    assert s["users"] == s["trips"] == s["bookings"] == s["audit_logs"] == []
    assert [u["id"] for u in s["staff"]] == [s["me"]["id"]]
    for kind, expected in (("settings", 403), ("candidate", 204), ("nonsense", 404)):
        r = await client.put(f"{API}/admin/panel/records/{kind}/x", json={"data": {"a": 1}}, headers=mod)
        assert r.status_code == expected, kind
    r = await client.post(f"{API}/admin/panel/staff", json={"email": "a@b.co", "role": "admin"}, headers=mod)
    assert r.status_code == 403


async def test_place_changes_reach_the_app(client):
    admin = await admin_headers(client)
    name = f"Panel Lake {uuid.uuid4().hex[:6]}"
    body = {"name": name, "category": "lake", **SWAT, "extras": {"city": "Mingora"}}
    r = await client.post(f"{API}/admin/panel/places", json=body, headers=admin)
    assert r.status_code == 201, r.text
    pid = r.json()["id"]
    # Not verified yet: invisible to travellers.
    assert (await client.get(f"{API}/places/{pid}")).status_code == 404

    patch = {
        "verification_status": "verified",
        "name": f"{name} New",
        "best_months": [5, 6],
        "photo_url": "https://example.com/a.jpg",
        "extras": {"safetyNotes": "Carry water"},
    }
    r = await client.patch(f"{API}/admin/panel/places/{pid}", json=patch, headers=admin)
    assert r.status_code == 204, r.text
    shown = (await client.get(f"{API}/places/{pid}")).json()
    assert shown["name"] == f"{name} New" and shown["best_months"] == [5, 6]
    assert [p["url"] for p in shown["photos"]] == ["https://example.com/a.jpg"]
    assert shown["category"] == "lake"  # not sent, so not changed
    state = await _state(client, admin)
    assert state["records"]["place"][pid] == {"city": "Mingora", "safetyNotes": "Carry water"}
    assert {"place.create", "place.update"} <= {
        a["action"] for a in state["audit_logs"] if a["entity_id"] == pid
    }

    # Outside both app regions (Lahore).
    r = await client.patch(
        f"{API}/admin/panel/places/{pid}", json={"lat": 31.52, "lng": 74.35}, headers=admin
    )
    assert r.status_code == 422 and r.json()["code"] == "outside_regions"

    assert (await client.delete(f"{API}/admin/places/{pid}", headers=admin)).status_code == 204
    assert (await client.get(f"{API}/places/{pid}")).status_code == 404
    assert pid not in {p["id"] for p in (await _state(client, admin))["places"]}


async def test_seed_does_not_bring_back_a_renamed_place(client):
    admin = await admin_headers(client)
    before = (await _state(client, admin))["places"]
    target = next(p for p in before if p["name"] == "Jarogo Waterfall")
    url = f"{API}/admin/panel/places/{target['id']}"
    assert (await client.patch(url, json={"name": "Jarogo Falls"}, headers=admin)).status_code == 204
    await asyncio.to_thread(
        subprocess.run, [sys.executable, "-m", "scripts.seed"], check=True, capture_output=True
    )
    names = [p["name"] for p in (await _state(client, admin))["places"]]
    assert "Jarogo Falls" in names and "Jarogo Waterfall" not in names and len(names) == len(before)
    assert (await client.patch(url, json={"name": "Jarogo Waterfall"}, headers=admin)).status_code == 204


async def test_hazard_switch_and_danger_radius(client):
    from app.db.session import SessionLocal
    from app.modules.hazards.repository import HazardRepository

    admin = await admin_headers(client)
    place = next(p for p in (await _state(client, admin))["places"] if p["name"] == "Malam Jabba Ski Resort")
    hazard = {
        "type": "landslide",
        "severity": "danger",
        "title": "Panel landslide",
        "geometry": {"type": "Point", "coordinates": [place["lng"], place["lat"] + 0.009]},  # ~1 km away
    }
    r = await client.post(
        f"{API}/admin/panel/hazards", json={"hazard": hazard, "extras": {"region": "KP"}}, headers=admin
    )
    assert r.status_code == 201, r.text
    hid = r.json()["id"]

    async def blocked() -> bool:
        async with SessionLocal() as s:
            return bool(await HazardRepository(s).blocked_place_ids([uuid.UUID(place["id"])]))

    async def save_radius(m: int) -> None:
        r = await client.put(
            f"{API}/admin/panel/records/settings/platform",
            json={"data": {"spatialEvictionRadiusMeters": m}},
            headers=admin,
        )
        assert r.status_code == 204, r.text

    async def shown_in_app() -> bool:
        r = await client.get(f"{API}/hazards/active", params={"bbox": "72.0,34.5,73.0,35.9"})
        return hid in {h["id"] for h in r.json()}

    assert not await blocked()  # default radius: 300 m
    await save_radius(1500)
    assert await blocked()
    await save_radius(300)

    assert await shown_in_app()
    for active in (False, True, False):
        r = await client.patch(f"{API}/admin/panel/hazards/{hid}", json={"active": active}, headers=admin)
        assert r.status_code == 204, r.text
        assert await shown_in_app() is active


async def test_hidden_review_leaves_the_app(client):
    admin = await admin_headers(client)
    place = next(p for p in (await _state(client, admin))["places"] if p["name"] == "Fizagat Park")
    traveller, _ = await register(client)
    here = {"lat": place["lat"], "lng": place["lng"]}
    assert (
        await client.post(f"{API}/places/{place['id']}/checkins", json=here, headers=traveller)
    ).status_code == 201
    r = await client.post(
        f"{API}/places/{place['id']}/reviews", json={"rating": 1, "body": "spam"}, headers=traveller
    )
    rid = r.json()["id"]
    for hidden in (True, False):
        r = await client.patch(
            f"{API}/admin/panel/reviews/{rid}",
            json={"hidden": hidden, "extras": {"status": "Rejected" if hidden else "Resolved"}},
            headers=admin,
        )
        assert r.status_code == 204, r.text
        shown = (await client.get(f"{API}/places/{place['id']}/reviews")).json()["items"]
        assert (rid in {x["id"] for x in shown}) is not hidden

    mod, _ = await _staff_headers(client, admin, "moderator")
    seen = next(x for x in (await _state(client, mod))["reviews"] if x["id"] == rid)
    assert seen["author_id"] is None and seen["author_name"] == "Panel"  # first name only


async def test_staff_must_have_an_account(client):
    admin = await admin_headers(client)
    r = await client.post(
        f"{API}/admin/panel/staff", json={"email": "nobody@example.com", "role": "moderator"}, headers=admin
    )
    assert r.status_code == 404 and "register in the app" in r.json()["detail"]
