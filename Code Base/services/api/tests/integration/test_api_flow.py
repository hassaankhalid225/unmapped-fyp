"""End-to-end API flow on a real PostGIS database (seeded demo data)."""

from __future__ import annotations

import uuid

API = "/api/v1"


async def _register(client) -> dict[str, str]:
    email = f"t{uuid.uuid4().hex[:8]}@example.com"
    r = await client.post(
        f"{API}/auth/register", json={"full_name": "Test User", "email": email, "password": "secret123"}
    )
    assert r.status_code == 201, r.text
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


async def _admin(client) -> dict[str, str]:
    r = await client.post(f"{API}/auth/login", json={"email": "admin@unmapped.pk", "password": "1234"})
    if r.status_code != 200:
        r = await client.post(
            f"{API}/auth/login", json={"email": "admin@unmapped.pk", "password": "ChangeMe123"}
        )
    assert r.status_code == 200, r.text
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


async def test_health(client):
    assert (await client.get("/health")).json() == {"status": "ok"}


async def test_auth_errors(client):
    r = await client.post(f"{API}/auth/login", json={"email": "nobody@example.com", "password": "x"})
    assert r.status_code == 401 and r.json()["code"] == "invalid_credentials"
    r = await client.post(
        f"{API}/auth/register", json={"full_name": "A B", "email": "a@b.com", "password": "short"}
    )
    assert r.status_code == 422
    assert (await client.get(f"{API}/users/me")).status_code == 401


async def test_refresh_rotation(client):
    email = f"r{uuid.uuid4().hex[:8]}@example.com"
    tok = (
        await client.post(
            f"{API}/auth/register", json={"full_name": "Rita R", "email": email, "password": "secret123"}
        )
    ).json()
    r1 = await client.post(f"{API}/auth/refresh", json={"refresh_token": tok["refresh_token"]})
    assert r1.status_code == 200
    r2 = await client.post(f"{API}/auth/refresh", json={"refresh_token": tok["refresh_token"]})
    assert r2.status_code == 401, "old refresh token must be revoked after rotation"


async def test_trip_generate_reroute_offline(client):
    h = await _register(client)
    regions = (await client.get(f"{API}/regions")).json()
    assert {r["slug"] for r in regions} >= {"swat-malam-jabba", "murree-galiyat"}

    body = {
        "region_slug": "murree-galiyat",
        "start": {"lat": 33.6844, "lng": 73.0479, "label": "Islamabad"},
        "start_date": "2027-06-12",
        "days": 2,
        "pace": "normal",
        "interests": ["viewpoint", "trail"],
        "budget_band": "mid",
        "vehicle_type": "car",
    }
    r = await client.post(f"{API}/trips", json=body, headers=h)
    assert r.status_code == 201, r.text
    trip = r.json()
    stops = [s for d in trip["itinerary"] for s in d["stops"]]
    assert stops, "itinerary must contain stops"
    assert trip["summary"]["budget_pkr"]["total"] > 0
    first_ids = {s["place"]["id"] for s in stops}

    locked = stops[0]["place"]["id"]
    r = await client.post(
        f"{API}/trips/{trip['id']}/reroute",
        json={"scope": "trip", "locked_place_ids": [locked], "stability_ratio": 0.5, "seed": 3},
        headers=h,
    )
    assert r.status_code == 200, r.text
    v2 = r.json()
    assert v2["version"] == 2
    new_ids = {s["place"]["id"] for d in v2["itinerary"] for s in d["stops"]}
    assert locked in new_ids
    assert new_ids != first_ids

    assert len((await client.get(f"{API}/trips/{trip['id']}/versions", headers=h)).json()) == 2
    r = await client.post(f"{API}/trips/{trip['id']}/versions/1/restore", headers=h)
    assert r.json()["version"] == 1

    bundle = (await client.get(f"{API}/trips/{trip['id']}/offline-bundle", headers=h)).json()
    assert bundle["emergency_contacts"][0]["number"] == "1122"
    assert len(bundle["tile_bbox"]) == 4

    lst = (await client.get(f"{API}/trips", headers=h)).json()
    assert lst["items"][0]["id"] == trip["id"]

    other = await _register(client)
    assert (await client.get(f"{API}/trips/{trip['id']}", headers=other)).status_code == 404


async def test_places_checkin_and_review(client):
    h = await _register(client)
    page = (await client.get(f"{API}/places", params={"q": "Pindi"})).json()
    place = page["items"][0]
    detail = (await client.get(f"{API}/places/{place['id']}")).json()
    assert detail["verification_status"] == "verified"

    far = await client.post(
        f"{API}/places/{place['id']}/checkins", json={"lat": 33.0, "lng": 73.0}, headers=h
    )
    assert far.status_code == 422 and far.json()["code"] == "too_far"
    assert (
        await client.post(f"{API}/places/{place['id']}/reviews", json={"rating": 5}, headers=h)
    ).status_code == 422

    near = await client.post(
        f"{API}/places/{place['id']}/checkins",
        json={"lat": place["lat"] + 0.001, "lng": place["lng"]},
        headers=h | {"Idempotency-Key": "k-" + uuid.uuid4().hex},
    )
    assert near.status_code == 201, near.text
    r = await client.post(
        f"{API}/places/{place['id']}/reviews", json={"rating": 5, "body": "Great"}, headers=h
    )
    assert r.status_code == 201
    assert (await client.get(f"{API}/places/{place['id']}")).json()["rating_count"] >= 1

    nearby = (
        await client.get(f"{API}/places/nearby", params={"lat": place["lat"], "lng": place["lng"]})
    ).json()
    assert any(p["id"] == place["id"] for p in nearby)


async def test_moderation_and_hazards(client):
    user = await _register(client)
    admin = await _admin(client)
    region = (await client.get(f"{API}/regions/swat-malam-jabba")).json()

    sub = await client.post(
        f"{API}/places/submissions",
        json={"region_id": region["id"], "name": "Secret Meadow", "lat": 34.9, "lng": 72.5},
        headers=user,
    )
    assert sub.status_code == 201
    assert (await client.get(f"{API}/admin/candidates", headers=user)).status_code == 403

    queue = (await client.get(f"{API}/admin/candidates", headers=admin)).json()
    cid = next(c["id"] for c in queue if c["name"] == "Secret Meadow")
    r = await client.post(
        f"{API}/admin/candidates/{cid}/approve",
        json={"category": "meadow", "safety_tier": "B"},
        headers=admin,
    )
    assert r.status_code == 200, r.text
    assert r.json()["is_hidden"] is True

    hz = await client.post(
        f"{API}/admin/hazards",
        json={
            "type": "landslide",
            "severity": "danger",
            "title": "Landslide near Shingrai",
            "geometry": {"type": "Point", "coordinates": [72.43, 34.833]},
        },
        headers=admin,
    )
    assert hz.status_code == 201, hz.text
    active = (await client.get(f"{API}/hazards/active", params={"bbox": "72.0,34.5,73.0,35.9"})).json()
    assert any(a["title"] == "Landslide near Shingrai" for a in active)

    stats = (await client.get(f"{API}/admin/stats", headers=admin)).json()
    assert stats["active_alerts"] >= 1 and stats["users"] >= 2
    logs = (await client.get(f"{API}/admin/audit-logs", headers=admin)).json()
    assert {"candidate.approve", "hazard.create"} <= {log["action"] for log in logs}
