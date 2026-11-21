# API Specification — Unmapped v1

Base URL: `https://unmapped-api.92-5-11-155.sslip.io/api/v1` (local: `http://localhost:8000/api/v1`).
The live OpenAPI docs are generated from code (`/docs` for Swagger, `/redoc`). Code is the source of truth. Keep this file in sync.

## Conventions
- JSON, `snake_case`, UTC ISO-8601 timestamps.
- Auth: `Authorization: Bearer <access_token>`.
- Google Sign-In verifies tokens issued for Web, Android (`pk.unmapped.unmapped`), or iOS client IDs configured in backend settings.
- Errors use `application/problem+json`:
  ```json
  {"type":"about:blank","title":"Not Found","status":404,"detail":"Trip not found","code":"trip_not_found","request_id":"…"}
  ```
- Pagination: `?limit=20&cursor=<opaque>` → `{ "items": [...], "next_cursor": "…" | null }`.
- Idempotency for POSTs from offline queue: `Idempotency-Key` header.

## Endpoints

### System
| Method | Path | Auth | Description |
|---|---|---|---|
| GET | `/health` | – | Liveness (`{"status":"ok"}`) |
| GET | `/ready` | – | Readiness (PostGIS DB + Redis check) |

### Auth
| Method | Path | Body | Returns |
|---|---|---|---|
| POST | `/auth/register` | `{full_name, email, password}` | `TokenPair` |
| POST | `/auth/login` | `{email, password}` | `TokenPair` |
| POST | `/auth/google` | `{id_token}` | `TokenPair` (supports multi-client web/Android/iOS IDs) |
| POST | `/auth/refresh` | `{refresh_token}` | `TokenPair` |
| POST | `/auth/logout` | `{refresh_token}` | 204 |
| POST | `/auth/forgot-password` | `{email}` | `{"message":"Reset instructions sent if email exists"}` |
| POST | `/auth/reset-password` | `{token, new_password}` | `{"message":"Password reset successful"}` |

`TokenPair = {access_token, refresh_token, token_type:"bearer", expires_in}`

### Users & Explorer Passport
| Method | Path | Body / Notes |
|---|---|---|
| GET | `/users/me` | Current profile |
| PATCH | `/users/me` | `{full_name?, avatar_url?, home_city?}` |
| PUT | `/users/me/preferences` | `{pace, interests, budget_band, vehicle_type}` |
| DELETE | `/users/me` | Account deletion & GDPR purge |
| GET | `/users/me/saved-places` | Wishlist items: `[{"id","saved_at","place":PlaceSummary}]` |
| POST | `/users/me/saved-places` | `{place_id}` → 201 |
| DELETE | `/users/me/saved-places/{place_id}` | Remove from wishlist → 204 |
| GET | `/users/me/checkins` | Passport stamps, total spots visited, and explorer tier (`Trailblazer`, `Highlander`, `Peak Seeker`, `Platinum Explorer`) |

### Regions
| GET `/regions` | GET `/regions/{slug}` |

### Places
| Method | Path | Notes |
|---|---|---|
| GET | `/places?region=&category=&hidden=&q=&limit=&cursor=` | Verified places only for travellers |
| GET | `/places/nearby?lat=&lng=&radius_m=` | PostGIS spatial radius query |
| GET | `/places/{id}` | Full details + photos + review summary |
| POST | `/places/{id}/checkins` | `{lat, lng, photo_url?}` → 201 / 422 if > 500 m |
| POST | `/places/{id}/reviews` | `{rating, body}` |
| POST | `/places/submissions` | `{name, lat, lng, region_id, description, photo_url?}` → candidate |
| GET | `/places/submissions/mine` | Submissions created by the authenticated user |

### Trips & Planner
| Method | Path | Body / notes |
|---|---|---|
| POST | `/trips` | `TripCreate` → generates v1 with OSRM curved route polylines → `TripDetail` |
| GET | `/trips` | List user trips (paginated) |
| GET | `/trips/{id}` | `TripDetail` (current version) |
| PATCH | `/trips/{id}` | `{title}` |
| DELETE | `/trips/{id}` | 204 |
| POST | `/trips/{id}/reroute` | `RerouteRequest` → new version with stability constraint |
| GET | `/trips/{id}/versions` | List all historical versions |
| POST | `/trips/{id}/versions/{n}/restore` | Restore specific version as active |
| GET | `/trips/{id}/offline-bundle` | Complete self-contained JSON bundle for offline viewing |

### Bookings, Guides & Experiences
| Method | Path | Body / Notes |
|---|---|---|
| GET | `/guides?region_id=` | List verified local guides with rating, rate PKR/day, languages, vehicle |
| GET | `/guides/{id}` | Guide detail and specialties |
| GET | `/experiences?region_id=&featured_only=` | Curated tour packages (Swat Valley, Malam Jabba, Galiyat) |
| GET | `/experiences/{slug}` | Tour package details, inclusions, highlights, pricing |
| POST | `/bookings` | `{booking_type: "guide"|"experience", guide_id?, experience_id?, region_id, start_date, days, guests, notes?}` → returns `BookingOut` with `booking_code` (e.g. `UNM-PK-8A3F9C`), total PKR, and 10% platform commission |
| GET | `/bookings` | List user bookings |
| GET | `/bookings/{id}` | Booking details |
| PATCH | `/bookings/{id}/cancel` | Cancel booking (updates status to `cancelled`) |

### Social & Safety (Live Location, Groups, Albums)
| Method | Path | Body / Notes |
|---|---|---|
| POST | `/trips/{trip_id}/shares` | `{recipient_label, duration_hours?}` → creates opt-in live location share session, returns `share_code` and public URL |
| GET | `/trips/{trip_id}/shares` | List active location shares for the trip |
| DELETE | `/trips/{trip_id}/shares/{share_id}` | Revoke live sharing session immediately |
| POST | `/trips/shares/{share_code}/ping` | `{lat, lng, battery_pct?}` → traveller app heartbeat ping |
| GET | `/trips/shares/{share_code}` | Public tracking view for family (lat/lng, battery, last ping; returns 404 if revoked or expired) |
| POST | `/trips/{trip_id}/invite` | Generate 8-character invite code for collaborative trip |
| POST | `/trips/join/{code}` | Join a shared group trip as member |
| GET | `/trips/{trip_id}/members` | List trip collaborators and roles |
| DELETE | `/trips/{trip_id}/members/{user_id}` | Remove member from trip |
| POST | `/trips/{trip_id}/photos` | `{image_url, caption?, place_id?, taken_at?}` → upload to trip album |
| GET | `/trips/{trip_id}/photos` | List all photos taken during trip |
| DELETE | `/trips/{trip_id}/photos/{photo_id}` | Remove photo from album |
| GET | `/notifications` | List user notifications (`hazard`, `booking`, `verification`, `trip`, `system`) |
| PATCH | `/notifications/{id}/read` | Mark notification as read |
| POST | `/notifications/read-all` | Mark all notifications as read |

### Hazards, Weather & ML Research Endpoints
| Method | Path | Purpose |
|---|---|---|
| GET | `/hazards/active?bbox=minLng,minLat,maxLng,maxLat` | Active road closures & weather hazards by geographic envelope |
| POST | `/hazards/classify-text` | `{text: "Murree road closed due to heavy snow"}` → M1/M2 classification (extracts mountain corridor, hazard type, road status) |
| GET | `/hazards/replay-benchmark` | Research evaluation engine: backtests historical events (Murree 2022 snowstorm, Swat River 2025 flood) against baseline planners |
| GET | `/weather/daily?lat=&lng=&start=&days=` | Weather forecast proxy cached in Redis |

### Admin (role ≥ moderator)
| Method | Path | Notes |
|---|---|---|
| GET | `/admin/stats` | High-level summary metrics (places, users, trips, candidates) |
| GET | `/admin/analytics?region_id=` | 30-day interactive time-series (trips, bookings, completion rates, revenue profile) |
| GET | `/admin/bookings` | Order & booking activities table with status filter, sorting, and pagination |
| PATCH | `/admin/bookings/{id}` | `{status: "confirmed"|"completed"|"cancelled"}` |
| GET | `/admin/candidates?status=&region=&sort=-credibility` | Moderation queue |
| POST | `/admin/candidates/{id}/approve` | `{name?, lat?, lng?, category, safety_tier, best_months}` |
| POST | `/admin/candidates/{id}/reject` | `{reason}` |
| POST | `/admin/candidates/{id}/merge` | `{place_id}` |
| CRUD | `/admin/places` | Manage verified places |
| CRUD | `/admin/hazards` | Create active hazard advisories or expire old alerts |
| GET/PATCH | `/admin/users` | Manage roles (`moderator`, `admin`) and suspension |
| GET | `/admin/audit-logs` | Immutable audit trail of administrative actions |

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
Default 60 req/min per user/IP. `/auth/*` is 10/min. `/trips` POST and reroute are 20/hour per user.
