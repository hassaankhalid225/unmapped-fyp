# System Architecture — Unmapped

## 1. Architectural style

- **Modular monolith** backend (FastAPI). Each business capability is a module with its own router, service, repository and models. Modules can be extracted into services later without rewrites (ADR-0002).
- **Separate ML package** (`Code Base/ml`). Training runs offline. The API loads exported artifacts (ONNX / joblib) through adapters in `app/ml/`.
- **Offline-first mobile client** with a local cache (Hive) and a sync queue.
- **Self-hosted routing** (OSRM) on the Pakistan OSM extract. This avoids per-request map costs (ADR-0003).

## 2. Container diagram (C4 level 2)

```mermaid
flowchart LR
  subgraph Client
    M[Flutter app]
    AD[Next.js admin]
  end
  subgraph Backend [Docker host]
    API[FastAPI API<br/>modules + planner]
    WK[Worker<br/>ARQ / Redis queue]
    OSRM[OSRM]
    PG[(PostgreSQL 16<br/>+ PostGIS)]
    RD[(Redis 7)]
  end
  subgraph Offline
    PIPE[Pipelines<br/>ingest + ML batch]
    TRAIN[ML training<br/>Colab/Kaggle GPU]
  end
  M --> API
  AD --> API
  API --> PG
  API --> RD
  API --> OSRM
  WK --> PG
  WK --> RD
  PIPE --> PG
  TRAIN -->|model artifacts| API
  API --> EXT[Open-Meteo · Google Places photos]
```

## 3. Backend module map

| Module | Responsibility | Key tables |
|---|---|---|
| `auth` | register, login, Google sign-in, refresh, logout | users, refresh_tokens |
| `users` | profile, preferences, delete account | users, user_preferences |
| `regions` | supported regions, bounding boxes, anchors | regions |
| `places` | spots CRUD, search, nearby, details | places, place_photos, place_aliases |
| `verification` | candidates, check-ins, submissions, moderation | spot_candidates, checkins, reviews |
| `trips` | create/generate/list/delete trips, versions, re-route | trips, itinerary_versions, itinerary_stops |
| `hazards` | alerts CRUD, active alerts by bbox/route | hazard_alerts |
| `weather` | forecast proxy + cache | (redis) |
| `admin` | KPIs, audit log | audit_logs |
| `planner` (lib) | OPTW optimizer, budget estimator | — |
| `ml` (adapters) | NER, classifier, credibility, travel time, duration | model_registry |

## 4. Key flows

### 4.1 Generate itinerary

```mermaid
sequenceDiagram
  participant App
  participant API as Trips module
  participant P as Places repo
  participant H as Hazards
  participant R as Routing (OSRM + M4)
  participant O as Optimizer
  App->>API: POST /trips {start, region, days, date, prefs}
  API->>P: verified spots in region (PostGIS)
  API->>H: active alerts in region
  API->>API: filter by season, hazard, category
  API->>API: score spots (interest match, credibility, popularity, hidden bonus)
  API->>R: duration matrix (cached in Redis)
  API->>O: solve OPTW (days, time windows, durations M5)
  O-->>API: day routes
  API->>API: budget estimate, persist version
  API-->>App: Itinerary (days → stops)
```

### 4.2 Hidden-spot discovery (batch)

```mermaid
flowchart LR
  S[Sources: public posts CSV, YouTube transcripts, in-app submissions] --> N[Normalise text<br/>Roman-Urdu norm, dedupe]
  N --> M1[M1 NER]
  M1 --> M2[M2 classifier]
  M2 -->|hidden/known| G[Geocoder<br/>anchors + gazetteer + geotags]
  G --> CL[Cluster mentions → candidate]
  CL --> M3[M3 credibility + safety]
  M3 --> Q[(spot_candidates)]
  Q --> MOD[Admin verification]
  MOD --> PL[(places verified)]
  CI[User check-ins] --> M3
```

### 4.3 Offline sync
1. Download: `GET /trips/{id}/offline-bundle` returns a JSON bundle (itinerary, places, alerts, emergency numbers) and a tile bbox. The app fetches the tiles and stores everything in Hive.
2. Offline actions (check-in, review) go into `sync_queue`.
3. On reconnect, the queue is flushed with idempotency keys.

## 5. Performance design

| Concern | Decision |
|---|---|
| Spatial queries | PostGIS `geography(Point,4326)` + GiST index; `ST_DWithin` |
| Distance matrix | OSRM `/table` (one call per trip) cached in Redis by sorted ID set + profile (24 h TTL) |
| Optimizer | Pure-Python heuristic, O(n² · d), n ≤ 150 after pre-filter; target < 500 ms |
| Payloads | gzip, compact schemas, pagination (cursor) |
| Mobile | `const` widgets, Riverpod `select`, image caching, marker clustering, isolate for JSON > 100 KB |
| Search | `pg_trgm` trigram index on names and aliases |

## 6. Deployment (pilot)

Single VPS (4 vCPU / 8 GB) running Docker Compose: api ×2, worker, postgres, redis, osrm, caddy (TLS). The admin panel goes on Vercel. ML training runs on Kaggle/Colab GPU. Details: `14-DevOps-Deployment.md`.

## 7. Cross-cutting

- **Config:** `pydantic-settings` reading `.env`. One `Settings` object.
- **Errors:** a typed `AppError` hierarchy maps to the RFC 7807 problem+json shape.
- **Logging:** structlog JSON with a `request_id` middleware.
- **IDs:** UUIDv7 (sortable).
- **Versioning:** URL prefix `/api/v1`.
