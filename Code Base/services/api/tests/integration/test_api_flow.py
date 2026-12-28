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


async def test_saved_places_passport_and_password_reset(client):
    email = f"pw{uuid.uuid4().hex[:8]}@example.com"
    r = await client.post(
        f"{API}/auth/register", json={"full_name": "Reset User", "email": email, "password": "Password1"}
    )
    assert r.status_code == 201
    h = {"Authorization": f"Bearer {r.json()['access_token']}"}

    places = (await client.get(f"{API}/places")).json()["items"]
    pid = places[0]["id"]

    # Save & list & unsave
    assert (await client.post(f"{API}/users/me/saved-places/{pid}", headers=h)).status_code == 201
    saved = (await client.get(f"{API}/users/me/saved-places", headers=h)).json()
    assert any(p["id"] == pid for p in saved)
    assert (await client.delete(f"{API}/users/me/saved-places/{pid}", headers=h)).status_code == 204

    # Passport
    passport = (await client.get(f"{API}/users/me/checkins", headers=h)).json()
    assert passport["explorer_tier"] == "Trailblazer"

    # Forgot + reset password
    fp = (await client.post(f"{API}/auth/forgot-password", json={"email": email})).json()
    assert fp["status"] == "sent" and fp["dev_token"] is not None
    rp = await client.post(
        f"{API}/auth/reset-password", json={"token": fp["dev_token"], "new_password": "NewPassword9"}
    )
    assert rp.status_code == 204
    assert (
        await client.post(f"{API}/auth/login", json={"email": email, "password": "NewPassword9"})
    ).status_code == 200


async def test_guides_experiences_bookings_and_admin_analytics(client):
    user = await _register(client)
    admin = await _admin(client)

    guides = (await client.get(f"{API}/guides")).json()
    exps = (await client.get(f"{API}/experiences")).json()
    assert len(guides) >= 3 and len(exps) >= 3

    b = await client.post(
        f"{API}/bookings",
        json={
            "booking_type": "experience",
            "experience_id": exps[0]["id"],
            "start_date": "2027-07-15",
            "guests": 2,
        },
        headers=user,
    )
    assert b.status_code == 201, b.text
    booking = b.json()
    assert booking["total_pkr"] == exps[0]["price_pkr"] * 2
    assert booking["commission_pkr"] > 0

    my_b = (await client.get(f"{API}/bookings", headers=user)).json()
    assert any(x["id"] == booking["id"] for x in my_b)

    analytics = (await client.get(f"{API}/admin/analytics", headers=admin)).json()
    assert analytics["total_revenue_pkr"] >= booking["total_pkr"]
    assert len(analytics["daily_series"]) == 30

    patched = await client.patch(
        f"{API}/admin/bookings/{booking['id']}", json={"status": "completed"}, headers=admin
    )
    assert patched.status_code == 200 and patched.json()["status"] == "completed"


async def test_family_share_group_trip_and_album(client):
    owner = await _register(client)
    friend = await _register(client)

    trip_res = await client.post(
        f"{API}/trips",
        json={
            "region_slug": "swat-malam-jabba",
            "start": {"lat": 34.7717, "lng": 72.3602, "label": "Mingora"},
            "start_date": "2027-08-01",
            "days": 2,
        },
        headers=owner,
    )
    assert trip_res.status_code == 201
    trip_id = trip_res.json()["id"]

    # Family live location share -> ping -> view -> revoke
    sh = (
        await client.post(
            f"{API}/trips/{trip_id}/shares",
            json={"recipient_label": "Home", "duration_hours": 12},
            headers=owner,
        )
    ).json()
    code = sh["share_code"]
    ping = await client.post(
        f"{API}/trips/shares/{code}/ping",
        json={"lat": 34.8, "lng": 72.5, "battery_pct": 85},
        headers=owner,
    )
    assert ping.status_code == 200 and ping.json()["battery_pct"] == 85
    pub = await client.get(f"{API}/trips/shares/{code}")
    assert pub.status_code == 200 and pub.json()["last_lat"] == 34.8
    assert (await client.delete(f"{API}/trips/{trip_id}/shares/{sh['id']}", headers=owner)).status_code == 204
    assert (await client.get(f"{API}/trips/shares/{code}")).status_code == 404

    # Group invite & join
    inv = (await client.post(f"{API}/trips/{trip_id}/invite", headers=owner)).json()
    joined = await client.post(f"{API}/trips/join/{inv['invite_code']}", headers=friend)
    assert joined.status_code == 200
    members = (await client.get(f"{API}/trips/{trip_id}/members", headers=friend)).json()
    assert len(members) == 2

    # Trip photo album
    ph = await client.post(
        f"{API}/trips/{trip_id}/photos",
        json={"image_url": "https://example.com/swat.jpg", "caption": "Mahodand sunset"},
        headers=friend,
    )
    assert ph.status_code == 201
    photos = (await client.get(f"{API}/trips/{trip_id}/photos", headers=owner)).json()
    assert len(photos) == 1


async def test_discovered_candidates_reach_the_moderation_queue(client):
    """`unmapped-ml discover` output -> import script -> admin queue, with trained-model versions."""
    from scripts.import_candidates import run

    version = "|".join(
        ["unmapped-ml-0.1.0"]
        + [f"{m}-20261224T212407" for m in ("m1_ner", "m2_classifier", "m3_credibility")]
    )
    row = {"name": "زیرو پوائنٹ", "lat": 34.8, "lng": 72.57, "uncertainty_m": 5000, "model_version": version}
    await run([row], "swat-malam-jabba")
    queue = (await client.get(f"{API}/admin/candidates", headers=await _admin(client))).json()
    assert next(c for c in queue if c["name"] == row["name"])["status"] == "new"
