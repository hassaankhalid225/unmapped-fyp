# Database Design — Unmapped

PostgreSQL 16 with the `postgis`, `pg_trgm` and `citext` extensions. Every primary key is a UUIDv7 (`uuid7()`). Timestamps are `timestamptz` in UTC. The source of truth is the SQLAlchemy models in `Code Base/services/api/app/modules/*/models.py` and the Alembic migrations (`313ab2bed6bd` initial schema, `7f9a2c4d8e10` full app features).

## 1. ERD

```mermaid
erDiagram
  users ||--o| user_preferences : has
  users ||--o{ refresh_tokens : has
  users ||--o{ password_reset_tokens : has
  users ||--o{ trips : plans
  users ||--o{ checkins : makes
  users ||--o{ reviews : writes
  users ||--o{ saved_places : saves
  users ||--o{ bookings : creates
  users ||--o{ family_share_sessions : initiates
  users ||--o{ trip_members : belongs_to
  users ||--o{ trip_photos : uploads
  users ||--o{ notifications : receives

  regions ||--o{ places : contains
  regions ||--o{ trips : "planned in"
  regions ||--o{ spot_candidates : contains
  regions ||--o{ guides : hosts
  regions ||--o{ experiences : features
  regions ||--o{ bookings : "located in"

  places ||--o{ place_aliases : "known as"
  places ||--o{ place_photos : has
  places ||--o{ checkins : receives
  places ||--o{ reviews : receives
  places ||--o{ itinerary_stops : "used in"
  places ||--o{ saved_places : saved_by
  places ||--o{ trip_photos : tagged_in
  spot_candidates }o--o| places : "merged into"

  guides ||--o{ bookings : assigned_to
  experiences ||--o{ bookings : booked_for

  trips ||--o{ itinerary_versions : versions
  trips ||--o{ family_share_sessions : shares
  trips ||--o{ trip_members : includes
  trips ||--o{ trip_photos : stores
  itinerary_versions ||--o{ itinerary_stops : stops

  users ||--o{ hazard_alerts : creates
  users ||--o{ audit_logs : acts
```

## 2. Enums
- `user_role`: `traveller`, `moderator`, `admin`
- `place_category`: `viewpoint`, `lake`, `waterfall`, `meadow`, `trail`, `heritage`, `religious`, `food`, `market`, `park`, `adventure`, `other`
- `verification_status`: `candidate`, `pending`, `verified`, `rejected`
- `place_source`: `osm`, `ml`, `user`, `admin`
- `trip_status`: `draft`, `planned`, `active`, `completed`
- `hazard_type`: `road_closure`, `landslide`, `snow`, `flood`, `weather_warning`, `other`
- `hazard_severity`: `info`, `warning`, `danger`
- `vehicle_type`: `car`, `suv_4x4`, `motorbike`, `public`
- `booking_type`: `guide`, `experience`
- `booking_status`: `pending`, `confirmed`, `completed`, `cancelled`
- `group_role`: `owner`, `member`
- `notification_type`: `hazard`, `booking`, `verification`, `trip`, `system`
- `expense_category`: `fuel`, `food`, `stay`, `transport`, `tickets`, `guide`, `shopping`, `other`, `settlement`

## 3. Tables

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
id · region_id · name · location geography NULL · uncertainty_m · mention_count · distinct_authors · evidence jsonb (list of {source, text_snippet, url_hash, date}) · ml_scores jsonb ({ner, hidden_prob, credibility, safety_tier}) · model_version (≤ 200, versions of M1, M2 and M3) · status (new, in_review, merged, rejected, approved) · merged_into_place_id NULL · submitted_by NULL (FK users, ON DELETE SET NULL so account deletion keeps the anonymous submission) · created_at.

### checkins
id · user_id · place_id · location geography · distance_m · photo_url NULL · created_at · idempotency_key NULL. UNIQUE(user_id, idempotency_key) (`uq_checkins_user_id`): offline-queue keys are scoped per user.

### reviews
id · user_id (NULL after account deletion — review is anonymised) · place_id · rating 1–5 · body · is_hidden (set by a moderator; hidden reviews are left out of lists and averages) · created_at. UNIQUE(user_id, place_id). Index `ix_reviews_place_id_id (place_id, id)` for keyset pagination of `GET /places/{id}/reviews` (UUIDv7 ids are time-ordered). The API never exposes `user_id`; it shows an HMAC-SHA256 author id (salted with `HASH_SALT`) and the author's first name.

### trips
id · user_id · title · region_id · start_location geography · start_label · start_date date · days smallint · preferences jsonb · current_version_id NULL · status (draft, planned, active, completed) · created_at · updated_at.

### itinerary_versions
id · trip_id · version_no · params jsonb (seed, stability_ratio, locked, excluded) · summary jsonb (totals, budget) · created_at. UNIQUE(trip_id, version_no).

### itinerary_stops
id · version_id · day_index · order_index · place_id · arrive_at timestamptz · depart_at · travel_seconds · travel_meters · locked bool.

### hazard_alerts
id · type enum (road_closure, landslide, snow, flood, weather_warning, other) · severity enum (info, warning, danger) · title · description · geom geography(Geometry) · valid_from · valid_to NULL · source (ndma, pmd, nhmp, nha, admin, user) · source_url · created_by · created_at. GiST(geom), btree(valid_to).

### admin_records
kind · key (PK together) · data JSONB · updated_by · updated_at. What the admin panel stores and the core tables have no column for: candidate checklists, spot notes, services, routes, settings.

### audit_logs
id · actor_id · action · entity · entity_id · diff jsonb · ip · created_at.

### model_registry
id · name (m1_ner …) · version · metrics jsonb · artifact_uri · is_active · created_at.

### password_reset_tokens
| Column | Type | Notes |
|---|---|---|
| id | uuid PK | `uuid7()` |
| user_id | uuid FK | references `users.id` (ON DELETE CASCADE) |
| token_hash | varchar(64) UNIQUE | SHA-256 hash of 6-digit verification code |
| expires_at | timestamptz | 15 minutes validity |
| used_at | timestamptz NULL | set on successful password reset |
| created_at | timestamptz | |
Index: `ix_password_reset_tokens_user_id`.

### saved_places
| Column | Type | Notes |
|---|---|---|
| id | uuid PK | `uuid7()` |
| user_id | uuid FK | references `users.id` (ON DELETE CASCADE) |
| place_id | uuid FK | references `places.id` (ON DELETE CASCADE) |
| created_at | timestamptz | |
Constraints & Indexes: UNIQUE(`user_id`, `place_id`), `ix_saved_places_user_id`, `ix_saved_places_place_id`.

### guides
| Column | Type | Notes |
|---|---|---|
| id | uuid PK | `uuid7()` |
| region_id | uuid FK | references `regions.id` |
| full_name | varchar(120) | |
| phone | varchar(32) NULL | contact info |
| bio | text NULL | verified bio & credentials |
| languages | varchar(32)[] | e.g. `{"Urdu","English","Pashto"}` |
| specialties | varchar(48)[] | e.g. `{"Trekking","Historical","Jeep Safari"}` |
| vehicle_type | enum `vehicle_type` | default `suv_4x4` |
| daily_rate_pkr | int | integer PKR rate per day |
| rating | float | default 4.8 |
| trips_completed | int | default 0 |
| avatar_url | text NULL | |
| is_verified | bool | default true |
| is_active | bool | default true |
| created_at / updated_at | timestamptz | |
Index: `ix_guides_region_id`.

### experiences
| Column | Type | Notes |
|---|---|---|
| id | uuid PK | `uuid7()` |
| region_id | uuid FK | references `regions.id` |
| slug | varchar(120) UNIQUE | URL-friendly identifier |
| title | varchar(160) | package title |
| subtitle | varchar(200) NULL | brief teaser |
| description | text NULL | full tour package breakdown |
| duration_days | smallint | default 3 days |
| price_pkr | int | integer PKR package price |
| rating | float | default 4.8 |
| review_count | int | default 0 |
| category | varchar(48) | e.g. Mountains, Valleys, Hidden Gems |
| image_url | text NULL | high-res hero image |
| inclusions | jsonb | list of inclusions (e.g. 4x4 Jeep, Guide, Permits) |
| highlights | jsonb | key itinerary highlights |
| is_featured | bool | default false |
| is_active | bool | default true |
| created_at / updated_at | timestamptz | |
Indexes: `ix_experiences_region_id`, `ix_experiences_slug`.

### bookings
| Column | Type | Notes |
|---|---|---|
| id | uuid PK | `uuid7()` |
| booking_code | varchar(32) UNIQUE | e.g. `UNM-PK-XXXXXX` |
| user_id | uuid FK | references `users.id` (ON DELETE CASCADE) |
| region_id | uuid FK | references `regions.id` |
| booking_type | enum `booking_type` | `guide` or `experience` |
| guide_id | uuid FK NULL | references `guides.id` (ON DELETE SET NULL) |
| experience_id | uuid FK NULL | references `experiences.id` (ON DELETE SET NULL) |
| start_date | date | departure date |
| guests | smallint | number of travelers (default 1) |
| days | smallint | duration (default 1) |
| total_pkr | int | total booking amount |
| commission_pkr | int | platform revenue (10% of total) |
| status | enum `booking_status` | `pending`, `confirmed`, `completed`, `cancelled` |
| notes | text NULL | special requests |
| created_at / updated_at | timestamptz | |
Indexes: `ix_bookings_booking_code`, `ix_bookings_user_id`, `ix_bookings_region_id`, `ix_bookings_status`.

### family_share_sessions
| Column | Type | Notes |
|---|---|---|
| id | uuid PK | `uuid7()` |
| trip_id | uuid FK | references `trips.id` (ON DELETE CASCADE) |
| user_id | uuid FK | references `users.id` (ON DELETE CASCADE) |
| share_code | varchar(32) UNIQUE | cryptographically random 12-char token |
| recipient_label | varchar(80) | e.g. "Family", "Emergency Contact" |
| last_lat | float NULL | last pinged latitude |
| last_lng | float NULL | last pinged longitude |
| battery_pct | smallint NULL | device battery level % |
| last_ping_at | timestamptz NULL | timestamp of latest location heartbeat |
| expires_at | timestamptz | default 7 days from creation |
| revoked_at | timestamptz NULL | non-null if traveller revokes session early |
| created_at | timestamptz | |
Indexes: `ix_family_share_sessions_trip_id`, `ix_family_share_sessions_user_id`, `ix_family_share_sessions_share_code`.

### trip_members
| Column | Type | Notes |
|---|---|---|
| id | uuid PK | `uuid7()` |
| trip_id | uuid FK | references `trips.id` (ON DELETE CASCADE) |
| user_id | uuid FK | references `users.id` (ON DELETE CASCADE) |
| role | enum `group_role` | `owner` or `member` |
| invite_code | varchar(24) NULL | 8-char shareable join code |
| joined_at | timestamptz | |
Constraints & Indexes: UNIQUE(`trip_id`, `user_id`), `ix_trip_members_trip_id`, `ix_trip_members_user_id`, `ix_trip_members_invite_code`.

### trip_photos
| Column | Type | Notes |
|---|---|---|
| id | uuid PK | `uuid7()` |
| trip_id | uuid FK | references `trips.id` (ON DELETE CASCADE) |
| user_id | uuid FK | references `users.id` (ON DELETE CASCADE) |
| place_id | uuid FK NULL | references `places.id` (ON DELETE SET NULL) |
| image_url | text | hosted photo URL |
| caption | varchar(300) NULL | traveller notes |
| taken_at | timestamptz NULL | EXIF timestamp |
| created_at | timestamptz | |
Indexes: `ix_trip_photos_trip_id`, `ix_trip_photos_user_id`.

### notifications
| Column | Type | Notes |
|---|---|---|
| id | uuid PK | `uuid7()` |
| user_id | uuid FK | references `users.id` (ON DELETE CASCADE) |
| type | enum `notification_type` | `hazard`, `booking`, `verification`, `trip`, `system` |
| title | varchar(140) | notification headline |
| body | text | full notification message |
| data | jsonb | deep-linking payload (e.g. `{trip_id, booking_id}`) |
| is_read | bool | default false |
| created_at | timestamptz | |
Indexes: `ix_notifications_user_id`, `ix_notifications_is_read`.

### trip_expenses
One shared cost on a trip, or a settlement payment between two members (`category = settlement`).
| Column | Type | Notes |
|---|---|---|
| id | uuid PK | `uuid7()` |
| trip_id | uuid FK | references `trips.id` (ON DELETE CASCADE) |
| paid_by | uuid FK NULL | references `users.id` (ON DELETE SET NULL, so the group's ledger survives account deletion) |
| created_by | uuid FK NULL | references `users.id` (ON DELETE SET NULL) |
| title | varchar(120) | |
| category | enum `expense_category` | default `other` |
| amount_pkr | int | integer PKR, `CHECK (amount_pkr > 0)` |
| spent_on | date | Asia/Karachi calendar day |
| note | varchar(300) NULL | settlement method for settlements |
| created_at | timestamptz | |
Indexes: `ix_trip_expenses_trip_id`, `ix_trip_expenses_paid_by`.

### trip_expense_shares
How much of an expense each person owes. Shares of one expense always sum to its amount.
| Column | Type | Notes |
|---|---|---|
| id | uuid PK | `uuid7()` |
| expense_id | uuid FK | references `trip_expenses.id` (ON DELETE CASCADE) |
| user_id | uuid FK NULL | references `users.id` (ON DELETE SET NULL) |
| amount_pkr | int | `CHECK (amount_pkr >= 0)` |
Constraints: `UNIQUE (expense_id, user_id)`. Indexes: `ix_trip_expense_shares_expense_id`, `ix_trip_expense_shares_user_id`.

## 4. Key queries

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

## 5. Migration history

| Revision | File | Change |
|---|---|---|
| `313ab2bed6bd` | `20261109_313ab2bed6bd_initial_schema.py` | Core schema, PostGIS/trigram indexes, enums |
| `7f9a2c4d8e10` | `20261118_7f9a2c4d8e10_full_app_features.py` | Saved places, password reset, guides, experiences, bookings, social, notifications |
| `a3c5e7f9b1d2` | `20261122_a3c5e7f9b1d2_hardening_constraints.py` | `checkins` idempotency unique per user; `ix_reviews_place_id_id`; `spot_candidates.submitted_by` ON DELETE SET NULL |
| `c4e8a1d2f3b7` | `20261202_c4e8a1d2f3b7_trip_expenses.py` | `expense_category` enum; `trip_expenses`, `trip_expense_shares` (shared group costs and settle-up) |
| `e6a1c3d5f7b9` | `20261228_e6a1c3d5f7b9_admin_panel_records.py` | `admin_records` table; `reviews.is_hidden` |

All migrations are reversible (`alembic downgrade -1`). Downgrading `a3c5e7f9b1d2` restores the global
idempotency-key constraint and fails if two users have since reused the same key (clear duplicates first).

## 6. Data retention
- Refresh tokens: deleted 7 days after expiry.
- Check-in exact location: kept 12 months, then rounded to 3 decimals.
- Account deletion: hard delete of the user's personal rows. Reviews are anonymised.
