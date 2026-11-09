# Software Requirements Specification (SRS) — Unmapped

IEEE 830-style. Requirement IDs are referenced by code (PR descriptions), tests and the traceability matrix in §6.

## 1. Introduction

### 1.1 Purpose
This document defines the functional and non-functional requirements of the Unmapped MVP: the mobile app, admin panel, backend API, itinerary planner and ML pipeline.

### 1.2 Scope
In scope: the MVP features in `01-PRD.md` §6. Out of scope: Phase-2 features (requirements prefixed `P2-` are listed for completeness only).

### 1.3 Definitions
See `16-Glossary.md` (POI, Spot, Hidden spot, OPTW, Credibility score, Hazard alert, Re-route, Plan stability).

## 2. Overall description

### 2.1 System context

```mermaid
flowchart TB
  U[Traveller — Flutter app] -->|HTTPS/JSON| API[Unmapped API]
  A[Admin — Next.js] -->|HTTPS/JSON| API
  API --> DB[(PostgreSQL + PostGIS)]
  API --> R[(Redis)]
  API --> OSRM[OSRM routing — self-hosted]
  API --> W[Open-Meteo weather]
  API --> GP[Google Places — photos only]
  P[Pipelines] --> DB
  P --> ML[ML models]
  API --> ML
```

### 2.2 User classes
Traveller, Contributor (a traveller who submits or verifies spots), Local guide (Phase 2), Admin, Moderator.

### 2.3 Operating environment
Android 8+ (API 26) and iOS 14+. Admin runs on modern evergreen browsers. Backend runs on Linux containers.

## 3. Functional requirements

### 3.1 Authentication & profile (AUTH)
| ID | Requirement |
|---|---|
| FR-AUTH-01 | The system shall allow registration with name, email and password (min 8 chars, 1 letter, 1 number). |
| FR-AUTH-02 | The system shall allow sign-in with Google (OAuth 2.0 ID token verified server-side). |
| FR-AUTH-03 | The system shall issue a short-lived JWT access token (15 min) and a rotating refresh token (30 days). |
| FR-AUTH-04 | The system shall let users edit their profile: name, avatar, home city, travel preferences (pace, interests, budget band, vehicle). |
| FR-AUTH-05 | The system shall let users delete their account and all their personal data. |
| FR-AUTH-06 | The system shall enforce role-based access (`traveller`, `moderator`, `admin`). |

### 3.2 Trip planning (TRIP)
| ID | Requirement |
|---|---|
| FR-TRIP-01 | The user shall provide: start location (GPS or search), region/destination, number of days (1–10), start date, pace, interests (≥1), budget band, vehicle type. |
| FR-TRIP-02 | The system shall generate a day-wise itinerary using only spots with `verification_status = verified` and `is_active = true`. |
| FR-TRIP-03 | Each day shall respect a daily time budget (pace-dependent, default 08:00–18:30) and spot opening hours. |
| FR-TRIP-04 | Each stop shall include arrival time, departure time, visit duration, and travel time/distance from the previous stop. |
| FR-TRIP-05 | The itinerary shall include ≥ 1 hidden spot per day when a feasible one exists within the region. |
| FR-TRIP-06 | The system shall exclude spots whose access is blocked by an active hazard alert or whose season excludes the trip date. |
| FR-TRIP-07 | The system shall return an estimated PKR budget (fuel, entry fees, food band, stay band). |
| FR-TRIP-08 | The user shall be able to save, rename, delete and list trips. |
| FR-TRIP-09 | Generation shall be idempotent for the same input and seed. |

### 3.3 Re-route (RR)
| ID | Requirement |
|---|---|
| FR-RR-01 | The user shall be able to re-route the whole trip or one day. |
| FR-RR-02 | The user shall be able to lock places (must stay) and exclude places (must go). |
| FR-RR-03 | The re-routed plan shall retain at least `stability_ratio` (default 0.5) of the unlocked previous stops unless the user asks for "completely new". |
| FR-RR-04 | The re-routed plan shall introduce at least one new place when feasible. |
| FR-RR-05 | Each re-route shall create a new itinerary version. The user can revert to an earlier one. |

### 3.4 Places (PLACE)
| ID | Requirement |
|---|---|
| FR-PLACE-01 | The system shall show place details: name(s), category, photos, description, coordinates, hidden badge, credibility score (0–100), safety tier, access difficulty, best season, typical visit duration, opening hours, reviews. |
| FR-PLACE-02 | The user shall be able to search places by name (Urdu/Roman-Urdu/English, fuzzy). |
| FR-PLACE-03 | The user shall be able to mark "I visited" with an optional geotagged photo. The check-in is accepted only within 500 m of the spot. |
| FR-PLACE-04 | The user shall be able to submit a new spot (name, pin, photo, description). It enters the verification queue. |
| FR-PLACE-05 | The user shall be able to write a review (1–5 stars + text) after a check-in. |

### 3.5 Hazards & weather (HAZ)
| ID | Requirement |
|---|---|
| FR-HAZ-01 | The system shall store hazard alerts with type (road_closure, landslide, snow, flood, weather_warning, other), severity, geometry, validity window and source. |
| FR-HAZ-02 | Active alerts intersecting a trip route shall be shown on the itinerary and trigger a re-route suggestion. |
| FR-HAZ-03 | The system shall show a daily weather forecast per itinerary day (Open-Meteo), cached for 1 h. |
| FR-HAZ-04 | Emergency numbers (1122, 15, 130) shall be available offline. |

### 3.6 Offline (OFF)
| ID | Requirement |
|---|---|
| FR-OFF-01 | The user shall be able to download a trip: itinerary, place data, thumbnails and map tiles for the trip bounding box (zoom 8–15). |
| FR-OFF-02 | Downloaded trips shall open without network access. |
| FR-OFF-03 | Check-ins made offline shall be queued and synced when online. |

### 3.7 Admin (ADM)
| ID | Requirement |
|---|---|
| FR-ADM-01 | Moderators shall see a verification queue of spot candidates (from ML and user submissions), sorted by credibility. |
| FR-ADM-02 | Moderators shall approve, reject, edit (name, pin, category, season, safety) or merge duplicate candidates. |
| FR-ADM-03 | Admins shall create, edit and expire hazard alerts by drawing on a map. |
| FR-ADM-04 | Admins shall manage users (suspend, change role). |
| FR-ADM-05 | The dashboard shall show KPIs: users, trips/day, spots by status, verification rate, active alerts. |
| FR-ADM-06 | All admin actions shall be written to an audit log. |

### 3.8 ML pipeline (ML)
| ID | Requirement |
|---|---|
| FR-ML-01 | M1 shall extract place mentions (span + type) from Urdu, Roman-Urdu and English text. |
| FR-ML-02 | M2 shall classify each mention as `hidden`, `known` or `not_a_place`, plus tourist-worthiness. |
| FR-ML-03 | The geocoder shall resolve mentions to candidate coordinates using anchor POIs, geotags and gazetteer search. It returns a confidence and uncertainty radius. |
| FR-ML-04 | M3 shall output a credibility score (0–1) and a safety tier (A/B/C) with feature attributions. |
| FR-ML-05 | M4 shall predict a correction to OSRM travel time per road segment class. |
| FR-ML-06 | M5 shall predict visit duration by category and context. |
| FR-ML-07 | All models shall be versioned. Each prediction stores `model_version`. |

### 3.9 Phase 2 (not in MVP)
P2-SHARE-01 family live share (opt-in, expiring link) · P2-GROUP-01 group trips · P2-BOOK-01 guide/jeep booking · P2-ADS-01 sponsored listings · P2-ALBUM-01 on-device albums by place.

## 4. Non-functional requirements

| ID | Category | Requirement |
|---|---|---|
| NFR-PERF-01 | Performance | API p95 latency < 300 ms for reads, < 3 s for itinerary generation (5 days, 300 candidate spots). |
| NFR-PERF-02 | Performance | App cold start < 2.5 s on a mid-range Android (4 GB RAM). Scrolling at 60 fps. |
| NFR-PERF-03 | Performance | Map renders 500 markers with clustering without jank. |
| NFR-SCAL-01 | Scalability | Stateless API, horizontally scalable; Redis cache for travel-time matrices and weather. |
| NFR-AVAIL-01 | Availability | 99 % monthly uptime for the pilot. |
| NFR-SEC-01 | Security | OWASP ASVS L1; bcrypt/argon2 passwords; HTTPS only; rate limiting (60 req/min/user, 10/min for auth). |
| NFR-SEC-02 | Security | Secrets only in environment variables and never in the repository. |
| NFR-PRIV-01 | Privacy | Location sharing is opt-in, time-bound and revocable. Social author handles are stored only as salted hashes. |
| NFR-PRIV-02 | Privacy | Photos for albums never leave the device (P2). |
| NFR-USE-01 | Usability | SUS ≥ 75. WCAG AA contrast. Tap targets ≥ 48 dp. |
| NFR-I18N-01 | i18n | English UI for MVP. Strings externalised for Urdu in P2. |
| NFR-MAINT-01 | Maintainability | Modular structure (AGENTS.md); ≥ 70 % unit-test coverage on `planner/` and services. |
| NFR-OBS-01 | Observability | Structured JSON logs with request ID; `/health` and `/ready` endpoints; Sentry for crashes. |
| NFR-COST-01 | Cost | Pilot infrastructure ≤ USD 25/month. |

## 5. External interfaces

- **OSRM** HTTP `/table` and `/route` (self-hosted, Pakistan extract from Geofabrik).
- **Open-Meteo** forecast API (no key).
- **Google Places (New)** only `photos` and `reviews` for known places, within the free SKU quota.
- **Map tiles**: OSM-based raster/vector tiles (MapTiler free tier or self-hosted).

## 6. Traceability matrix (excerpt)

| Requirement | Design doc | Code | Test |
|---|---|---|---|
| FR-TRIP-02/03/04 | 07-Itinerary-Optimizer-Design | `services/api/app/planner/` | `tests/planner/test_optimizer.py` |
| FR-RR-03 | 07 §5 | `planner/optimizer.py::reroute` | `test_reroute_stability` |
| FR-ML-01..04 | 06-ML-System-Design | `ml/src/unmapped_ml/` | `ml/tests/` |
| FR-AUTH-03 | 10-Security-Privacy | `app/core/security.py` | `tests/core/test_security.py` |
| FR-HAZ-02 | 03 §4 | `modules/hazards/service.py` | `tests/modules/test_hazards.py` |
