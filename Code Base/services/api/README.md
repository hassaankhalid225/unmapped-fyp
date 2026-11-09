# Unmapped API (FastAPI)

Custom backend: auth, places, trips (itinerary planner), hazards, weather, admin/moderation.

```bash
pip install -e ".[dev]"           # Python 3.11+
cp .env.example .env
alembic upgrade head              # needs PostgreSQL 16 + PostGIS
python -m scripts.seed            # demo regions/places + admin@unmapped.pk / ChangeMe123
uvicorn app.main:app --reload     # http://localhost:8000/docs
pytest                            # unit + integration (integration skips without DB)
```

## Layout
```
app/
  core/          config · enums · constants · security · errors · logging · cache · rate_limit
  db/            base (mixins, pg_enum) · session · geo · ids (uuid7) · models (registry)
  api/           deps (auth, roles) · router (registers modules)
  modules/       _template · auth · users · regions · places · verification · trips · hazards · weather · admin
  planner/       constants · models · scoring · matrix · optimizer · budget   ← pure Python, no I/O
  integrations/  osrm · open_meteo · http
  ml/            adapters (M4/M5 with fallbacks)
alembic/         migrations (GiST/trigram indexes hand-written)
scripts/         seed + seed_data/*.json
tests/           planner · core · modules · integration
```

Rules: see `../../AGENTS.md`. Change tuning only in `app/planner/constants.py`, settings only in `app/core/config.py`.
