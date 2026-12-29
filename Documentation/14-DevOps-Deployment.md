# DevOps & Deployment — Unmapped

## 1. Local Development (Windows / Unix)
Prerequisites: Git, Docker Desktop, Python 3.12, Node 20, Flutter (stable 3.44.5), VS Code / Android Studio.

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
pytest tests                           # runs unit and integration test suite
```
Create the test DB once: `docker compose exec db createdb -U unmapped unmapped_test`.

- **Admin Web Panel**: `cd apps\admin; npm install; npm run dev` (starts on `http://localhost:3000`).
- **Mobile Client**: `cd apps\mobile; copy secrets.example.json secrets.json; flutter pub get; flutter run --dart-define-from-file=secrets.json`.

---

## 2. Continuous Integration (GitHub Actions)

Workflow files located in `.github/workflows/`:
1. **`ci.yml`**:
   - **`api` job**: Runs `ruff check .`, `ruff format --check .`, `mypy app/planner`, and `pytest` against live PostGIS 16 & Redis service containers.
   - **`ml` job**: Runs `pytest` verifying Roman-Urdu normalization, M1 road-status extraction, M2 hidden spot scoring, and cross-script toponym linking.
   - **`admin` job**: Runs `npm ci`, Next.js strict `tsc --noEmit` typecheck, and standalone `npm run build`.
   - **`mobile` job**: Runs Flutter `pub get`, `flutter analyze --no-fatal-infos`, and Flutter unit/widget test suite (16/16 tests pass).
2. **`ios.yml`**:
   - Compiles iOS app on `macos-15` runner with pinned Flutter SDK.
   - Integrates Google Maps SDK and injects secrets into `ios/Flutter/Secrets.xcconfig` via `tool/ios_secrets.sh`.
   - Generates unsigned IPA artifact (`Unmapped-unsigned.ipa`).

---

## 3. Production Deployment Architecture (Live VPS)

The production environment is live and hosted on an ARM64 cloud instance.

### 3.1 Host & Network Specifications
| Parameter | Value | Notes |
|---|---|---|
| **Host IP** | `92.5.11.155` | ARM64 Ampere Altra CPU |
| **API Domain** | `https://unmapped-api.92-5-11-155.sslip.io` | Pointed to FastAPI backend |
| **Admin Domain** | `https://unmapped-admin.92-5-11-155.sslip.io` | Pointed to Next.js Admin panel |
| **Reverse Proxy** | External Caddy via `snipstream_default` | Automatic SSL certificates via Let's Encrypt / ZeroSSL |
| **Port Handling** | No host ports opened (80/443 untouched) | Routed via internal Docker bridge network without downtime |

### 3.2 Production Compose Stack (`docker-compose.prod.yml`)
The stack runs as an independent project named `unmapped` with strict resource bounds:
- **`unmapped-db`**: Multi-arch PostGIS 16 image (`imresamu/postgis:16-3.4` for ARM64 compatibility). Memory cap: **1.0 GB**.
- **`unmapped-redis`**: In-memory cache & rate limiter (`redis:7-alpine`). Memory cap: **256 MB**.
- **`unmapped-api`**: FastAPI modular backend with embedded ML models and automated startup migrations (`alembic upgrade head`). Memory cap: **1.5 GB**.
- **`unmapped-admin`**: Standalone production Next.js 15 container (`node:20-alpine`). Memory cap: **512 MB**.
- All containers configured with `restart: unless-stopped`. Total idle footprint: ~300 MB RAM.

---

## 4. Continuous Deployment Pipeline (`deploy-vps.yml`)

The repository automatically deploys to the live server on every push to `main` via `.github/workflows/deploy-vps.yml`:

```mermaid
flowchart LR
  Push[Git Push to main] --> CI[CI Checks Pass]
  CI --> SSH[SSH to VPS 92.5.11.155]
  SSH --> Pull[git pull origin main]
  Pull --> Build[docker compose build & up]
  Build --> Migrate[alembic upgrade head]
  Migrate --> Health[Check /health endpoint]
```

### Required GitHub Secrets & Variables
Configured under **Settings → Secrets and variables → Actions**:
- `VPS_HOST`: `92.5.11.155`
- `VPS_USERNAME`: SSH username (e.g. `root` or deployment user)
- `VPS_SSH_KEY`: OpenSSH private key for passwordless authentication
- `VPS_PORT`: `22`
- `VPS_APP_DIR`: `$HOME/unmapped`

---

## 5. Google Cloud, OAuth & Map Credentials

### 5.1 Google OAuth Client Architecture
To support seamless cross-platform "Continue with Google" authentication without exposing client secrets:
- **Package Name (Android)**: `pk.unmapped.unmapped`
- **Bundle ID (iOS)**: `pk.unmapped.unmapped`
- **Android Debug SHA-1**: `7CEA9471A8701DB922D55F07DB539807355A9E97`
- **Authorized Javascript Origins**:
  - `https://unmapped-admin.92-5-11-155.sslip.io`
  - `https://unmapped-api.92-5-11-155.sslip.io`
  - `http://localhost:3000`
- **Authorized Redirect URIs**:
  - `https://unmapped-admin.92-5-11-155.sslip.io/api/auth/callback/google`
  - `http://localhost:3000/api/auth/callback/google`

### 5.2 Multi-Client Backend Verification
The FastAPI backend (`Settings.effective_google_client_ids`) accepts and validates ID tokens across:
- `GOOGLE_WEB_CLIENT_ID`
- `GOOGLE_ANDROID_CLIENT_ID`
- `GOOGLE_IOS_CLIENT_ID`
- `GOOGLE_CLIENT_IDS` (comma-separated or JSON array)

#### Android signing key
Release APKs are signed with one fixed key. It is not in the repository: GitHub Actions reads it from the secrets `ANDROID_KEYSTORE_BASE64` and `ANDROID_KEYSTORE_PASSWORD` (alias `unmapped`). Keep a private backup of the file; without it, a new version cannot be installed over the old one.

The Android OAuth client in Google Cloud needs these two public values:
- Package name: `pk.unmapped.unmapped`
- SHA-1: `22:D7:39:F1:F3:AF:11:BF:31:E2:43:20:AF:C2:C2:49:40:AA:AE:9A`

### 5.3 Google Maps Platform Cost Safeguards ($0 Budget)
- **Maps SDK for Android & iOS**: 100% Free and unlimited by Google.
- **Routes API**: 10,000 free requests per month. Used for curved mountain polylines; results cached in database and Redis for 30 days. Fallback to self-hosted OSRM router occurs automatically when offline or if quota is exceeded.
- **Places API (New)**: 5,000 free sessions/month.
- **Safety Quotas**: Hard daily caps (e.g., max 100 requests/day) configured in Google Cloud Console to prevent unexpected billing.
- **API Key Security**: Restricted by Android package name + SHA-1, iOS bundle ID, and HTTP referrers. Never hardcoded into public repositories.

---

## 6. Operations & Monitoring

- **Health Checks**:
  - Liveness: `GET /health` (`{"status":"ok"}`)
  - Readiness: `GET /ready` (verifies live connection to PostGIS and Redis)
- **Database Backups**:
  - Automated database dumps via `infra/scripts/backup_db.sh` using `pg_dump` with gzip compression and 14-day local retention.
- **Audit & Security**:
  - Administrative actions tracked in `audit_logs` table.
  - Reset tokens and refresh tokens hashed using SHA-256 before persistence.
  - Production admin password seeded via `ADMIN_PASSWORD` in server `.env`.
