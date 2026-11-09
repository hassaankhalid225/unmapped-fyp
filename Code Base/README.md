# Code Base — Unmapped monorepo

Start with [`../AGENTS.md`](../AGENTS.md).

| Path | What | Verify |
|---|---|---|
| `services/api` | FastAPI backend + itinerary optimizer | `make api-test` (20 tests incl. PostGIS end-to-end) |
| `apps/mobile` | Flutter traveller app | `make mobile-analyze mobile-test` |
| `apps/admin` | Next.js moderation panel | `make admin-build` |
| `ml` | NER / classifier / credibility / travel-time | `make ml-test` |
| `pipelines` | ingestion (OSM, YouTube, manual CSV, hazard advisories) | `pytest pipelines` |
| `infra` | OSRM prep, Caddy, backups | — |

## Run everything locally
```bash
cp .env.example .env
make up                 # postgis + redis + api (migrates automatically) → http://localhost:8000/docs
make api-seed           # demo regions/places + admin@unmapped.pk / ChangeMe123
make admin-dev          # http://localhost:3000
cd apps/mobile && flutter run --dart-define=API_BASE_URL=http://10.0.2.2:8000/api/v1
```
Optional real road routing: `make osrm-prepare && docker compose --profile routing up -d osrm`, then set `OSRM_URL=http://osrm:5000`.
Without OSRM the planner uses a hill-road haversine model (`app/planner/constants.py`).
