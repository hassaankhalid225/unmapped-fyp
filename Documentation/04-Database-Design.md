# Database Design — Unmapped

PostgreSQL 16 with the `postgis`, `pg_trgm` and `citext` extensions. Every primary key is a UUIDv7. Timestamps are `timestamptz` in UTC. The source of truth is the SQLAlchemy models in `Code Base/services/api/app/modules/*/models.py` and the Alembic migrations.

## 1. ERD

```mermaid
erDiagram
  users ||--o| user_preferences : has
  users ||--o{ refresh_tokens : has
  users ||--o{ trips : plans
  users ||--o{ checkins : makes
  users ||--o{ reviews : writes
  regions ||--o{ places : contains
  regions ||--o{ trips : "planned in"
  regions ||--o{ spot_candidates : contains
  places ||--o{ place_aliases : "known as"
  places ||--o{ place_photos : has
  places ||--o{ checkins : receives
  places ||--o{ reviews : receives
  places ||--o{ itinerary_stops : "used in"
  spot_candidates }o--o| places : "merged into"
  trips ||--o{ itinerary_versions : versions
  itinerary_versions ||--o{ itinerary_stops : stops
  users ||--o{ hazard_alerts : creates
  users ||--o{ audit_logs : acts
```

## 2. Tables

### users
| Column | Type | Notes |
|---|---|---|
| id | uuid PK | |
| email | citext UNIQUE | |
| password_hash | text NULL | NULL for Google-only accounts |
| google_sub | text UNIQUE NULL | |
| full_name | text | |
| avatar_url | text NULL | |
| home_city | text NULL | |
| role | enum `user_role` (traveller, moderator, admin) | default traveller |
| is_active | bool | default true |
| created_at / updated_at | timestamptz | |

### user_preferences
| user_id PK/FK | pace enum (relaxed, normal, packed) | interests text[] | budget_band enum (low, mid, high) | vehicle_type enum (car, suv_4x4, motorbike, public) |

### refresh_tokens
id · user_id FK · token_hash (sha256) · expires_at · revoked_at NULL · user_agent · created_at. Index: (user_id), (token_hash UNIQUE).

### regions
id · slug UNIQUE · name · bbox `geometry(Polygon,4326)` · center `geography(Point)` · is_active.
Seed: `swat-malam-jabba`, `murree-galiyat`.

### places
| Column | Type | Notes |
|---|---|---|
| id | uuid PK | |
| region_id | uuid FK | |
| name / name_ur | text | |
| slug | text UNIQUE | |
| category | enum `place_category` (viewpoint, lake, waterfall, meadow, trail, heritage, religious, food, market, park, adventure, other) | |
| description | text | |
| location | geography(Point,4326) | GiST index |
| is_hidden | bool | not in OSM/Google at discovery time |
| credibility | real 0–1 | from M3 + crowd |
| safety_tier | char(1) A/B/C | A = family-safe |
| access_difficulty | smallint 1–5 | |
| best_months | smallint[] | 1–12 |
| visit_duration_min | int | M5 default |
| opening_hours | jsonb | `{"mon":[["08:00","18:00"]],…}` or null = always |
| entry_fee_pkr | int | |
| popularity | real 0–1 | |
| verification_status | enum (candidate, pending, verified, rejected) | |
| source | enum (osm, ml, user, admin) | |
| is_active | bool | |
| created_at / updated_at | timestamptz | |

Indexes: GiST(location), btree(region_id, verification_status), GIN trigram(name).

### place_aliases
id · place_id FK · alias · lang (en, ur, roman_ur). GIN trigram(alias).

### place_photos
id · place_id FK · url · attribution · source (google, user, admin) · width · height.

### spot_candidates
id · region_id · name · location geography NULL · uncertainty_m · mention_count · distinct_authors · evidence jsonb (list of {source, text_snippet, url_hash, date}) · ml_scores jsonb ({ner, hidden_prob, credibility, safety_tier}) · model_version · status (new, in_review, merged, rejected, approved) · merged_into_place_id NULL · submitted_by NULL · created_at.

### checkins
id · user_id · place_id · location geography · distance_m · photo_url NULL · created_at · idempotency_key UNIQUE.

### reviews
id · user_id · place_id · rating 1–5 · body · created_at. UNIQUE(user_id, place_id).

### trips
id · user_id · title · region_id · start_location geography · start_label · start_date date · days smallint · preferences jsonb · current_version_id NULL · status (draft, planned, active, completed) · created_at · updated_at.

### itinerary_versions
id · trip_id · version_no · params jsonb (seed, stability_ratio, locked, excluded) · summary jsonb (totals, budget) · created_at. UNIQUE(trip_id, version_no).

### itinerary_stops
id · version_id · day_index · order_index · place_id · arrive_at timestamptz · depart_at · travel_seconds · travel_meters · locked bool.

### hazard_alerts
id · type enum (road_closure, landslide, snow, flood, weather_warning, other) · severity enum (info, warning, danger) · title · description · geom geography(Geometry) · valid_from · valid_to NULL · source (ndma, pmd, nhmp, nha, admin, user) · source_url · created_by · created_at. GiST(geom), btree(valid_to).

### audit_logs
id · actor_id · action · entity · entity_id · diff jsonb · ip · created_at.

### model_registry
id · name (m1_ner …) · version · metrics jsonb · artifact_uri · is_active · created_at.

## 3. Key queries

```sql
-- verified spots in a region open during the trip month
SELECT * FROM places
WHERE region_id = :rid AND verification_status = 'verified' AND is_active
  AND (:month = ANY(best_months) OR best_months = '{}');

-- active hazards intersecting a route corridor (5 km buffer)
SELECT * FROM hazard_alerts
WHERE (valid_to IS NULL OR valid_to > now())
  AND ST_DWithin(geom, ST_GeogFromText(:route_wkt), 5000);
```

## 4. Data retention
- Refresh tokens: deleted 7 days after expiry.
- Check-in exact location: kept 12 months, then rounded to 3 decimals.
- Account deletion: hard delete of the user's personal rows. Reviews are anonymised.
