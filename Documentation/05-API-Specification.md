# API Specification — Unmapped v1

Base URL: `https://unmapped-api.92-5-11-155.sslip.io/api/v1` (local: `http://localhost:8000/api/v1`).
The live OpenAPI docs are generated from code (`/docs` for Swagger, `/redoc`). Code is the source of truth. Keep this file in sync.

## Conventions
- JSON, `snake_case`, UTC ISO-8601 timestamps.
- Auth: `Authorization: Bearer <access_token>`.
- Google Sign-In verifies tokens issued for Web, Android (`pk.unmapped.unmapped`), or iOS client IDs configured in backend settings.
- Errors use `application/problem+json` for **every** error — domain errors, validation (422, with an
  `errors` array), unknown routes (404), wrong method (405), body too large (413), rate limits (429, with
  `Retry-After`) and unexpected failures (500, generic message, no internals):
  ```json
  {"type":"about:blank","title":"Not Found","status":404,"detail":"Trip not found","code":"trip_not_found","request_id":"…"}
  ```
- Pagination: `?limit=20&cursor=<opaque>` → `{ "items": [...], "next_cursor": "…" | null }`. `limit` is capped
  (default 20, max 100 unless stated); an invalid cursor returns 422 `bad_cursor`. Plain list endpoints
  accept `?limit=` (default/max 100) so responses are always bounded.
- Idempotency for POSTs from offline queue: `Idempotency-Key` header (≤ 64 chars, scoped per user).
- Every user-supplied coordinate is validated against Pakistan bounds (lat 23–37.5, lng 60–78).
- URL fields (`avatar_url`, `photo_url`, `image_url`, `source_url`) are ≤ 2048 chars and reject
  `javascript:`, `data:` and `vbscript:` schemes.
- Request bodies over 1 MB (`MAX_REQUEST_BODY_BYTES`) are rejected with 413.
- `X-Request-ID` is echoed (client value kept if it matches `[A-Za-z0-9._-]{1,64}`, otherwise generated).
- Security headers on every response: `X-Content-Type-Options`, `X-Frame-Options: DENY`,
  `Referrer-Policy: no-referrer`, `Content-Security-Policy` (API paths), `Cache-Control: no-store` on
  authenticated requests, HSTS in staging/production.
- Interactive docs (`/docs`, `/redoc`, `/openapi.json`) are disabled in production.
- **Visibility rule:** public place endpoints, saved places, check-ins, reviews and generated itineraries
  only ever expose places with `verification_status = verified` and `is_active`. Anything else is 404.

## Endpoints

### System
| Method | Path | Auth | Description |
|---|---|---|---|
| GET | `/health` | – | Liveness (`{"status":"ok"}`); never touches dependencies |
| GET | `/ready` | – | Readiness: `{"status":"ok"|"degraded","db":…,"redis":…}`; **200** when all ok, **503** otherwise (3 s timeout per check) |

### Auth
| Method | Path | Body | Returns |
|---|---|---|---|
| POST | `/auth/register` | `{full_name, email, password}` | `TokenPair` |
| POST | `/auth/login` | `{email, password}` | `TokenPair` |
| POST | `/auth/google` | `{id_token}` | `TokenPair` (supports multi-client web/Android/iOS IDs) |
| POST | `/auth/refresh` | `{refresh_token}` | `TokenPair` |
| POST | `/auth/logout` | `{refresh_token}` | 204 |
| POST | `/auth/forgot-password` | `{email}` | `{"message":"Reset instructions sent if email exists"}` |
| POST | `/auth/reset-password` | `{token, new_password}` | 204 (all refresh tokens revoked) |

`TokenPair = {access_token, refresh_token, token_type:"bearer", expires_in}`

`forgot-password` actually returns `{status:"sent", message, dev_token}` (`dev_token` only in local/test
without SMTP). Refresh tokens rotate on every use; **re-using a rotated refresh token revokes all of that
user's sessions** (theft detection). Input bounds: password ≤ 128 chars, `id_token` ≤ 4096,
`refresh_token` ≤ 256. Login for an unknown email takes the same time as a wrong password.

### Users & Explorer Passport
| Method | Path | Body / Notes |
|---|---|---|
| GET | `/users/me` | Current profile |
| PATCH | `/users/me` | `{full_name?, avatar_url?, home_city?}` |
| GET | `/users/me/preferences` | `{pace, interests, budget_band, vehicle_type}` (defaults if never set) |
| PUT | `/users/me/preferences` | `{pace, interests, budget_band, vehicle_type}` → `UserOut` |
| DELETE | `/users/me` | Account deletion & GDPR purge |
| GET | `/users/me/saved-places` | Wishlist: `[PlaceSummary]`, newest first (places no longer verified are hidden) |
| POST | `/users/me/saved-places` | `{place_id}` → 201 `PlaceSummary` (404 if not a verified place) |
| POST | `/users/me/saved-places/{place_id}` | Same, id in the path → 201 `PlaceSummary` |
| DELETE | `/users/me/saved-places/{place_id}` | Remove from wishlist → 204 |
| GET | `/users/me/achievements` | `{level, next_level, badges_to_next_level, earned, total, stats, badges[]}`: 15 badges (explore, hidden spots, community, planning) with `progress/target`, computed from check-ins, reviews, approved submissions and trips |
| GET | `/users/me/checkins` | Passport stamps, total spots visited, and explorer tier (`Trailblazer`, `Highlander`, `Peak Seeker`, `Platinum Explorer`) |

### Regions
| GET `/regions` | GET `/regions/{slug}` |

### Places
| Method | Path | Notes |
|---|---|---|
| GET | `/places?region=&category=&hidden=&q=&limit=&cursor=` | Verified places only for travellers |
| GET | `/places/nearby?lat=&lng=&radius_m=` | PostGIS spatial radius query (lat/lng within Pakistan, radius 100–50 000 m) |
| GET | `/places/{id}` | Full details + photos + review summary (404 unless verified & active) |
| GET | `/places/{id}/reviews?limit=&cursor=` | Paginated reviews, newest first → `Page[PublicReview]` (public, no auth) |
| POST | `/places/{id}/checkins` | `{lat, lng, photo_url?}` + optional `Idempotency-Key` → 201 / 422 `too_far` if > 500 m / 409 `idempotency_conflict` |
| POST | `/places/{id}/reviews` | `{rating 1–5, body? ≤ 2000}` → 201; 422 `checkin_required` without a check-in; 409 `already_reviewed` |
| POST | `/places/submissions` | `{name, lat, lng, region_id, description, photo_url?}` → candidate |
| GET | `/places/submissions/mine?limit=` | Submissions created by the authenticated user (with their lat/lng) |

`PublicReview = {id, place_id, rating, body, author_id, author_name, created_at}` — `author_id` is a
16-hex-char HMAC-SHA256 of the user id (salted, non-reversible, stable per author); `author_name` is the
first name only. Both become `null` / `"Former traveller"` after the author deletes their account.

### Trips & Planner
| Method | Path | Body / notes |
|---|---|---|
| POST | `/trips` | `TripCreate` (+ optional `seed` for reproducible plans, FR-TRIP-09; `start_date` from yesterday up to 365 days ahead) → generates v1 → `TripDetail` |
| GET | `/trips` | List user trips (paginated) |
| GET | `/trips/{id}` | `TripDetail` (current version) |
| PATCH | `/trips/{id}` | `{title}` |
| DELETE | `/trips/{id}` | 204 |
| POST | `/trips/{id}/reroute` | `RerouteRequest` → new version with stability constraint |
| GET | `/trips/{id}/versions` | List all historical versions |
| POST | `/trips/{id}/versions/{n}/restore` | Restore specific version as active |
| GET | `/trips/{id}/offline-bundle` | Complete self-contained JSON bundle for offline viewing |
| GET | `/trips/{id}/readiness` | `ReadinessOut`: `verdict` (`go`, `caution`, `no_go`), `headline`, `reasons[{level, code, message}]`, weather-aware `packing[{key, title, items[{key, label, why?, qty?, essential}]}]`, `safety_tips`, `min_temp_c`, `snow_expected`, `forecast_available`. Rules only (`app/modules/trips/readiness.py`); any active **danger** alert on the route forces `no_go`, and heavy snow without a 4x4 forces `no_go` |

`TripDetail` is re-checked on every read: stops whose place is no longer verified/active are dropped, and
stops now within 300 m of an active **danger** hazard are removed with a `summary.warnings` entry and
`reroute_suggested: true` (hazards override plans, FR-HAZ-02). Other users' trips return 404.

### Bookings, Guides & Experiences
| Method | Path | Body / Notes |
|---|---|---|
| GET | `/guides?region_id=&q=&limit=` | List verified, active local guides with rating, rate PKR/day, languages, vehicle |
| GET | `/guides/{id}` | Guide detail and specialties |
| GET | `/experiences?region_id=&category=&featured_only=&limit=` | Curated tour packages (`featured` is accepted as a synonym) |
| GET | `/experiences/{id_or_slug}` | Tour package details by UUID or slug |
| POST | `/bookings` | `{booking_type: "guide"|"experience", guide_id?, experience_id?, region_id, start_date, days, guests, notes?}` → returns `BookingOut` with `booking_code` (e.g. `UNM-20261122-8A3F9C`), total PKR, and 10% platform commission. `start_date` may not be in the past (Asia/Karachi) |
| GET | `/bookings?limit=` | List user bookings |
| GET | `/bookings/{id}` | Booking details (owner only; others get 404) |
| PATCH | `/bookings/{id}/cancel` | Cancel booking (updates status to `cancelled`) |

### Social & Safety (Live Location, Groups, Albums)
| Method | Path | Body / Notes |
|---|---|---|
| POST | `/trips/{trip_id}/shares` | `{recipient_label, duration_hours?}` → creates opt-in live location share session, returns `share_code` and public URL |
| GET | `/trips/{trip_id}/shares` | List active location shares for the trip |
| DELETE | `/trips/{trip_id}/shares/{share_id}` | Revoke live sharing session immediately |
| POST | `/trips/shares/{share_code}/ping` | `{lat, lng, battery_pct?}` → traveller app heartbeat ping |
| GET | `/trips/shares/{share_code}` | Public tracking view for family (lat/lng, battery, last ping; returns 404 if revoked or expired). Rate-limited 30/min |
| POST | `/trips/{trip_id}/invite` | Generate 8-character invite code for collaborative trip |
| POST | `/trips/join/{code}` | Join a shared group trip as member. Rate-limited 30/min |
| GET | `/trips/{trip_id}/members` | List trip collaborators and roles |
| DELETE | `/trips/{trip_id}/members/{member_id}` | Remove member from trip (`member_id` = membership id **or** the member's user id) |
| POST | `/trips/{trip_id}/photos` | `{image_url, caption?, place_id?, taken_at?}` → upload to trip album |
| GET | `/trips/{trip_id}/photos` | List all photos taken during trip |
| DELETE | `/trips/{trip_id}/photos/{photo_id}` | Remove photo from album |
| GET | `/notifications?limit=` | List user notifications (`hazard`, `booking`, `verification`, `trip`, `system`), default 50 |
| PATCH or POST | `/notifications/{id}/read` | Mark notification as read → 204 |
| POST | `/notifications/read-all` | Mark all notifications as read |

### Shared Trip Expenses ("hisaab")
Access: the trip owner and members who joined with the invite code; anyone else gets 404. Money is
integer PKR. Anyone on the trip may add expenses; only the person who added a line, or the trip
owner, may delete it (403 `not_expense_owner`).

| Method | Path | Body / Notes |
|---|---|---|
| GET | `/trips/{trip_id}/expenses` | `[ExpenseOut]` newest first: `{id, title, category, amount_pkr, spent_on, note, paid_by{user_id, full_name}, shares[{user_id, full_name, amount_pkr}], is_settlement, can_delete}` |
| POST | `/trips/{trip_id}/expenses` | `{title, amount_pkr (1..5,000,000), category, paid_by_user_id?, split: "equal"\|"exact", split_user_ids?, exact_shares?[{user_id, amount_pkr}], spent_on?, note?}` → 201. Equal splits default to everyone on the trip, and leftover rupees go one each to the first people so shares always sum exactly. Exact shares must sum to `amount_pkr`. Everyone named must be on the trip (422 `not_on_trip`). Max 500 lines per trip (422 `expense_limit`) |
| DELETE | `/trips/{trip_id}/expenses/{expense_id}` | 204 |
| GET | `/trips/{trip_id}/expenses/summary` | `{total_spent_pkr, planned_budget_pkr, budget_used_pct, per_person_pkr, people, by_category, balances[{user_id, full_name, paid_pkr, owed_pkr, net_pkr}], settle_up[{from_person, to_person, amount_pkr}], my_net_pkr}`. Settlements are excluded from spending. `settle_up` is a deterministic greedy plan with at most n−1 transfers |
| POST | `/trips/{trip_id}/settlements` | `{to_user_id, amount_pkr, from_user_id?, method: cash\|jazzcash\|easypaisa\|bank\|other, note?}` → 201 `ExpenseOut` with `category: "settlement"` |

### Hazards, Weather & ML Research Endpoints
| Method | Path | Purpose |
|---|---|---|
| GET | `/hazards/active?bbox=minLng,minLat,maxLng,maxLat` | Active road closures & weather hazards by geographic envelope (422 `bad_bbox` if malformed/inverted) |
| POST | `/hazards/classify-text` | `{text: "Murree road closed due to heavy snow"}` → M1/M2 classification (extracts mountain corridor, hazard type, road status) |
| GET | `/hazards/replay-benchmark` | Research evaluation engine: backtests historical events (Murree 2022 snowstorm, Swat River 2025 flood) against baseline planners |
| GET | `/weather/daily?lat=&lng=&start=&days=` | Weather forecast proxy cached in Redis |

### Admin (role ≥ moderator)
| Method | Path | Notes |
|---|---|---|
| GET | `/admin/stats` | High-level summary metrics (places, users, trips, candidates) |
| GET | `/admin/analytics?region_id=` | 30-day interactive time-series (trips, bookings, completion rates, revenue profile) |
| GET | `/admin/ml/models` | Registered ML models (version, metrics, synthetic flag from `registry.json`) vs. the versions this API process serves (M4 travel time, M5 visit duration). Moderator+ |
| GET | `/admin/bookings` | Order & booking activities table with status filter, sorting, and pagination |
| PATCH | `/admin/bookings/{id}` | `{status: "confirmed"|"completed"|"cancelled"}` |
| GET | `/admin/candidates?status=&region=&sort=-credibility` | Moderation queue |
| POST | `/admin/candidates/{id}/approve` | `{name?, lat?, lng?, category, safety_tier, best_months}` |
| POST | `/admin/candidates/{id}/reject` | `{reason}` |
| POST | `/admin/candidates/{id}/merge` | `{place_id}` |
| CRUD | `/admin/places` | Manage verified places |
| CRUD | `/admin/hazards` | Create active hazard advisories or expire old alerts |
| GET/PATCH | `/admin/users` | Manage roles (`moderator`, `admin`) and suspension (admin only). Admins cannot modify themselves (403 `self_modification`); suspending a user revokes all their refresh tokens |
| GET | `/admin/audit-logs` | Immutable audit trail of administrative actions |
| GET | `/admin/panel/state` | Everything the admin panel shows, in one answer. Moderators get no users, trips, bookings or audit log |
| POST | `/admin/panel/places` | Add a place; the region comes from its coordinates (422 `outside_regions`) |
| PATCH | `/admin/panel/places/{id}` | Change only the fields sent, plus panel-only `extras` |
| POST | `/admin/panel/hazards` | Publish an alert with panel-only `extras` |
| PATCH | `/admin/panel/hazards/{id}` | `{active, valid_to?, extras}`: pause, resolve or re-activate an alert |
| PATCH | `/admin/panel/reviews/{id}` | `{hidden, extras}`: hide a review in the app or show it again |
| POST | `/admin/panel/staff` | `{email, role}`: make an existing account a moderator or admin (admin only) |
| PUT | `/admin/panel/records/{kind}/{key}` | Merge data into a panel record. `candidate`, `service`, `route`; admin only: `itinerary`, `settings` |

## Example Payloads

### Trip Generation (`POST /trips`)
```jsonc
{
  "region_slug": "swat-malam-jabba",
  "start": {"lat": 33.6844, "lng": 73.0479, "label": "Islamabad"},
  "start_date": "2026-12-20",
  "days": 3,
  "pace": "normal",               // relaxed | normal | packed
  "interests": ["viewpoint","lake","food"],
  "budget_band": "mid",           // low | mid | high
  "vehicle_type": "car"           // car | suv_4x4 | motorbike | public
}
```

### Generated Trip Detail with OSRM Polylines (`TripDetail`)
```jsonc
{
  "id": "019323f4-0000-7000-8000-000000000001",
  "title": "Swat · 3 days",
  "start_date": "2026-12-20",
  "days": 3,
  "version": 1,
  "summary": {
    "total_travel_km": 312.4,
    "total_travel_min": 540,
    "hidden_spots": 4,
    "budget_pkr": {"fuel": 18000, "entry": 1500, "food": 9000, "stay": 24000, "total": 52500}
  },
  "itinerary": [
    {
      "day_index": 0,
      "date": "2026-12-20",
      "route_polyline": "u{~vD...poly_encoded...", // OSRM curved mountain road geometry
      "weather": {"t_min": 2, "t_max": 9, "code": 3, "summary": "Overcast"},
      "stops": [
        {
          "place": {
            "id": "019323f4-0000-7000-8000-000000000010",
            "name": "Spin Khwar Lake",
            "is_hidden": true,
            "credibility": 0.88,
            "lat": 35.15,
            "lng": 72.60,
            "category": "lake"
          },
          "arrive_at": "2026-12-20T10:40:00+05:00",
          "depart_at": "2026-12-20T12:10:00+05:00",
          "travel_seconds": 2700,
          "travel_meters": 21000,
          "locked": false
        }
      ]
    }
  ],
  "alerts": []
}
```

### Booking Creation (`POST /bookings`)
```jsonc
// Request
{
  "booking_type": "experience",
  "experience_id": "01933e10-0000-7000-8000-000000000001",
  "region_id": "019318a0-0000-7000-8000-000000000001",
  "start_date": "2026-12-25",
  "days": 3,
  "guests": 2,
  "notes": "Need vegetarian food during trek"
}

// Response (201 Created)
{
  "id": "01933e20-0000-7000-8000-000000000001",
  "booking_code": "UNM-PK-749E2A",
  "booking_type": "experience",
  "status": "pending",
  "start_date": "2026-12-25",
  "guests": 2,
  "days": 3,
  "total_pkr": 49998,
  "commission_pkr": 4999,
  "created_at": "2026-11-22T01:00:00Z"
}
```

### Family Live Location Heartbeat (`POST /trips/shares/{share_code}/ping`)
```jsonc
// Ping payload sent periodically while on active journey
{
  "lat": 34.7725,
  "lng": 72.3610,
  "battery_pct": 84
}

// Response
{
  "status": "ok",
  "share_code": "f78a2e19c0b4",
  "expires_at": "2026-11-29T01:00:00Z"
}
```

## Rate limits
Limits are keyed per authenticated user (JWT `sub`), falling back to client IP. Default 60 req/min per
route. Every `/auth/*` endpoint (including `refresh` and `logout`) is 10/min. `/trips` POST and reroute are
20/hour. Public code lookups (`GET /trips/shares/{code}`, `POST /trips/join/{code}`) are 30/min. `/health`
and `/ready` are exempt. Exceeding a limit returns 429 problem+json with `Retry-After`. In production run
uvicorn with `--proxy-headers` and `FORWARDED_ALLOW_IPS=<proxy ip>` so the real client IP is used.

Admin hazard creation validates GeoJSON (`Point`/`LineString`/`Polygon` and Multi* variants, ≤ 5000
positions, valid lng/lat ranges) and requires `valid_to > valid_from`.
