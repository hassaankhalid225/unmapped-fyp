# API Specification — Unmapped v1

Base URL: `https://api.unmapped.pk/api/v1` (local: `http://localhost:8000/api/v1`).
The live OpenAPI docs are at `/docs` (Swagger) and `/redoc`, generated from code. Code is the source of truth. Keep this file in sync.

## Conventions
- JSON, `snake_case`, UTC ISO-8601 timestamps.
- Auth: `Authorization: Bearer <access_token>`.
- Errors use `application/problem+json`:
  ```json
  {"type":"about:blank","title":"Not Found","status":404,"detail":"Trip not found","code":"trip_not_found","request_id":"…"}
  ```
- Pagination: `?limit=20&cursor=<opaque>` → `{ "items": [...], "next_cursor": "…" | null }`.
- Idempotency for POSTs from the offline queue: `Idempotency-Key` header.

## Endpoints

### System
| Method | Path | Auth | Description |
|---|---|---|---|
| GET | `/health` | – | liveness |
| GET | `/ready` | – | DB + Redis check |

### Auth
| Method | Path | Body | Returns |
|---|---|---|---|
| POST | `/auth/register` | `{full_name, email, password}` | `TokenPair` |
| POST | `/auth/login` | `{email, password}` | `TokenPair` |
| POST | `/auth/google` | `{id_token}` | `TokenPair` |
| POST | `/auth/refresh` | `{refresh_token}` | `TokenPair` |
| POST | `/auth/logout` | `{refresh_token}` | 204 |

`TokenPair = {access_token, refresh_token, token_type:"bearer", expires_in}`

### Users
| GET `/users/me` | PATCH `/users/me` | PUT `/users/me/preferences` | DELETE `/users/me` |

### Regions
| GET `/regions` | GET `/regions/{slug}` |

### Places
| Method | Path | Notes |
|---|---|---|
| GET | `/places?region=&category=&hidden=&q=&limit=&cursor=` | verified only for travellers |
| GET | `/places/nearby?lat=&lng=&radius_m=` | |
| GET | `/places/{id}` | full details + photos + review summary |
| POST | `/places/{id}/checkins` | `{lat, lng, photo_url?}` → 201 / 422 if > 500 m |
| POST | `/places/{id}/reviews` | `{rating, body}` |
| POST | `/places/submissions` | `{name, lat, lng, region_id, description, photo_url?}` → candidate |

### Trips
| Method | Path | Body / notes |
|---|---|---|
| POST | `/trips` | `TripCreate` → generates v1 → `TripDetail` |
| GET | `/trips` | list (paginated) |
| GET | `/trips/{id}` | `TripDetail` (current version) |
| PATCH | `/trips/{id}` | `{title}` |
| DELETE | `/trips/{id}` | 204 |
| POST | `/trips/{id}/reroute` | `RerouteRequest` → new version |
| GET | `/trips/{id}/versions` | list |
| POST | `/trips/{id}/versions/{n}/restore` | |
| GET | `/trips/{id}/offline-bundle` | everything needed offline |

```jsonc
// TripCreate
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

// RerouteRequest
{
  "scope": "trip",                // trip | day
  "day_index": null,              // required if scope = day
  "locked_place_ids": ["…"],
  "excluded_place_ids": ["…"],
  "stability_ratio": 0.5,         // 0 = completely new, 1 = keep all
  "seed": 42
}

// TripDetail
{
  "id": "…", "title": "Swat · 3 days", "start_date": "2026-12-20", "days": 3,
  "version": 2,
  "summary": {"total_travel_km": 312.4, "total_travel_min": 540, "hidden_spots": 4,
              "budget_pkr": {"fuel": 18000, "entry": 1500, "food": 9000, "stay": 24000, "total": 52500}},
  "itinerary": [
    {"day_index": 0, "date": "2026-12-20",
     "weather": {"t_min": 2, "t_max": 9, "code": 3, "summary": "Overcast"},
     "stops": [
       {"place": {"id":"…","name":"Zero Point","is_hidden":true,"credibility":0.86,"lat":34.81,"lng":72.57,"category":"viewpoint","thumbnail":"…"},
        "arrive_at":"2026-12-20T10:40:00+05:00","depart_at":"2026-12-20T11:40:00+05:00",
        "travel_seconds":2700,"travel_meters":21000,"locked":false}
     ]}
  ],
  "alerts": []
}
```

### Hazards & weather
| GET `/hazards/active?bbox=minLng,minLat,maxLng,maxLat` | POST `/hazards/classify-text` | GET `/hazards/replay-benchmark` | GET `/weather/daily?lat=&lng=&start=&days=` |

### Auth password reset & User wishlist / passport
| Method | Path | Purpose |
|---|---|---|
| POST | `/auth/forgot-password` `{email}` | Sends 6-digit time-bound reset code (SMTP optional) |
| POST | `/auth/reset-password` `{token, new_password}` | Resets password & revokes refresh tokens |
| GET/POST/DELETE | `/users/me/saved-places[/{place_id}]` | User saved places (wishlist) |
| GET | `/users/me/checkins` | Visited places passport & explorer tier |

### Guides, Experiences & Bookings
| Method | Path | Purpose |
|---|---|---|
| GET | `/guides` / `/guides/{id}` | Verified local guides by region |
| GET | `/experiences` / `/experiences/{id}` | Curated regional tour packages |
| POST/GET | `/bookings` | Create & list bookings (PKR + platform commission) |
| PATCH | `/bookings/{id}/cancel` | Cancel own booking |

### Social & Safety (opt-in, time-bound, revocable)
| Method | Path | Purpose |
|---|---|---|
| POST/GET/DELETE | `/trips/{trip_id}/shares[/{share_id}]` | Opt-in time-bound family live location share |
| POST/GET | `/trips/shares/{share_code}[/ping]` | Update or view live location (404 when expired/revoked) |
| POST/GET/DELETE | `/trips/{trip_id}/invite`, `/trips/join/{code}`, `/trips/{trip_id}/members` | Group trip collaboration |
| GET/POST/DELETE | `/trips/{trip_id}/photos[/{photo_id}]` | Trip photo album |
| GET/POST | `/notifications`, `/notifications/{id}/read`, `/notifications/read-all` | User alerts & notifications |

### Admin (role ≥ moderator)
| Method | Path |
|---|---|
| GET | `/admin/stats` |
| GET | `/admin/analytics?region_id=` |
| GET/PATCH | `/admin/bookings[/{id}]` |
| GET | `/admin/candidates?status=&region=&sort=-credibility` |
| POST | `/admin/candidates/{id}/approve` `{name?, lat?, lng?, category, safety_tier, best_months}` |
| POST | `/admin/candidates/{id}/reject` `{reason}` |
| POST | `/admin/candidates/{id}/merge` `{place_id}` |
| CRUD | `/admin/places` |
| CRUD | `/admin/hazards` |
| GET/PATCH | `/admin/users` |
| GET | `/admin/audit-logs` |

## Rate limits
Default 60 req/min per user/IP. `/auth/*` is 10/min. `/trips` POST and reroute are 20/hour per user.
