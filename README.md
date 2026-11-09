# Unmapped — AI Travel Planner for Pakistan

> **Discover the Pakistan that maps don't show.**
> Final Year Project (BSSE, University of Sargodha) + research paper + real SaaS product.

Unmapped plans realistic, day-wise trips across Pakistan's northern regions. It also surfaces
**verified hidden spots**: places that locals and travellers talk about on social media but that
are missing from Google Maps or OpenStreetMap. A **self-trained ML pipeline** finds these spots
in Urdu/Roman-Urdu/English posts, geolocates them and scores how credible and safe they are.
A **time-window-aware optimizer** then turns them into feasible multi-day itineraries.

---

## Repository layout

```
Final Year Product/
├── AGENTS.md              ← START HERE if you are a developer or an AI agent
├── PROJECT-CONTEXT.md     ← full background, research findings, decisions, next steps
├── CLAUDE.md              ← pointer to AGENTS.md (for Claude Code)
├── PROJECT-STATUS.md      ← live task board: what is done / in progress / next
├── Documentation/         ← PRD, SRS, architecture, DB, API, ML, ADRs, roadmap …
├── Research/              ← competitor analysis, literature review, gaps, paper plan, dataset
├── App Design/            ← design system, tokens, user flows, screen specs
└── Code Base/             ← the monorepo (mobile, admin, api, ml, pipelines, infra)
```

## Code Base at a glance

| Path | What | Stack |
|---|---|---|
| `Code Base/apps/mobile` | Traveller app (Android + iOS) | Flutter 3, Riverpod, go_router, flutter_map, Hive |
| `Code Base/apps/admin` | Admin & moderation web panel | Next.js 15 (App Router), TypeScript, Tailwind |
| `Code Base/services/api` | Custom backend + itinerary planner | FastAPI, SQLAlchemy 2 (async), PostgreSQL + PostGIS, Redis |
| `Code Base/ml` | Self-trained models (NER, hidden-spot classifier, credibility, travel-time) | PyTorch, HF Transformers, LightGBM |
| `Code Base/pipelines` | Data ingestion (posts, OSM, hazard advisories) | Python |
| `Code Base/infra` | Docker Compose, OSRM routing, scripts | Docker |

## Quick start (local dev)

```bash
cd "Code Base"
cp .env.example .env            # fill secrets
make up                         # postgres+postgis, redis, api, admin (docker)
make api-test                   # backend + planner unit tests
cd apps/mobile && flutter pub get && flutter run
```

Full setup: `Documentation/14-DevOps-Deployment.md`.

## Core idea in one diagram

```mermaid
flowchart LR
  A[Public posts / vlogs / user submissions] --> B[M1 Spot-mention NER]
  B --> C[M2 Hidden-spot classifier]
  C --> D[Geocoder + M3 Credibility & safety]
  D --> E[(Verified spots DB — PostGIS)]
  E --> F[Itinerary optimizer OPTW]
  G[M4 travel-time / M5 visit-duration] --> F
  H[Hazard alerts NDMA/PMD/NHMP] --> F
  F --> I[Flutter app: map + day cards + re-route]
```

## Team

| Name | Role |
|---|---|
| Hassaan Khalid | Lead / Mobile / Backend |
| _TBD_ | ML & Research |
| _TBD_ | Admin panel & Data |

Supervisor: _TBD_ — University of Sargodha, Dept. of Software Engineering.

## License

Proprietary. All rights reserved by the project team (to be revisited before commercial launch).
