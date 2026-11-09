# DevOps & Deployment

## 1. Local development (Windows)
Prerequisites: Git, Docker Desktop, Python 3.12, Node 20, Flutter (stable), VS Code / Android Studio. Make via Git Bash or WSL (optional).

```powershell
cd "D:\Work\My Work\Final Year Product\Code Base"
copy .env.example .env
docker compose up -d db redis          # PostGIS + Redis
cd services\api
python -m venv .venv; .venv\Scripts\activate
pip install -e ".[dev]"
alembic upgrade head
python -m scripts.seed
uvicorn app.main:app --reload          # http://localhost:8000/docs
pytest                                 # needs the DB from docker (unmapped_test DB: see below)
```
Create the test DB once: `docker compose exec db createdb -U unmapped unmapped_test`.

Admin: `cd apps\admin; npm install; npm run dev`.
Mobile: see `Code Base/apps/mobile/README.md` (`flutter create .` once to generate platform folders).

## 2. CI (GitHub Actions — `.github/workflows/ci.yml`)
| Job | Steps |
|---|---|
| api | ruff, format check, pytest against PostGIS + Redis service containers |
| ml | pytest |
| admin | `npm ci`, typecheck, build |
| mobile | `flutter pub get`, analyze, test |

## 3. Pilot hosting (≈ USD 15–25 / month)
| Component | Where | Notes |
|---|---|---|
| API + worker + PostGIS + Redis + OSRM + Caddy | 1 VPS (4 vCPU / 8 GB, e.g. Hetzner CX32 / DigitalOcean) | `docker compose --profile routing up -d`; OSRM Pakistan graph needs ~1.5 GB RAM |
| Admin | Vercel (free) | `API_URL` env = `https://api.unmapped.pk/api/v1` |
| Map tiles | MapTiler free tier / self-hosted PMTiles | OSM public tiles are dev-only |
| ML training | Kaggle / Colab GPU (free) | artifacts → VPS `ml/artifacts` |
| Mobile | Play Console (USD 25 one-time); TestFlight (Apple dev USD 99/yr) | Android first |

## 4. Release process
1. Merge to `main` with CI green.
2. Tag `vX.Y.Z` (semantic versioning). `CHANGELOG.md` entry.
3. VPS: `git pull && docker compose build api && docker compose up -d api` (migrations run on start).
4. Mobile: bump `version:` in `pubspec.yaml`, `flutter build appbundle --release --obfuscate --split-debug-info=build/symbols --dart-define-from-file=prod.json`.

## 5. Operations
- Health: `/health` (liveness) and `/ready` (DB + Redis) for uptime monitoring (UptimeRobot free).
- Backups: `infra/scripts/backup_db.sh` nightly via cron (14-day retention) plus a weekly off-site copy.
- Logs: structured JSON → `docker compose logs`; add Grafana Loki later if needed.
- Secrets: `.env` on the server only (never in git). Rotate `JWT_SECRET` → all users re-login.
