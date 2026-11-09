# One-time local setup on Windows (PowerShell). Run from "Code Base":  .\scripts\setup-windows.ps1
$ErrorActionPreference = "Stop"
if (-not (Test-Path .env)) { Copy-Item .env.example .env }

Write-Host "1/5 Starting PostGIS + Redis (Docker Desktop must be running)..."
docker compose up -d db redis
Start-Sleep -Seconds 8
docker compose exec -T db createdb -U unmapped unmapped_test 2>$null

Write-Host "2/5 Backend venv + migrations + seed..."
Push-Location services\api
if (-not (Test-Path .venv)) { python -m venv .venv }
.\.venv\Scripts\python -m pip install -q -e ".[dev]"
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
.\.venv\Scripts\alembic upgrade head
.\.venv\Scripts\python -m scripts.seed
.\.venv\Scripts\pytest -q
Pop-Location

Write-Host "3/5 ML package..."
Push-Location ml
..\services\api\.venv\Scripts\python -m pip install -q -e ".[dev]"
..\services\api\.venv\Scripts\pytest -q
Pop-Location

Write-Host "4/5 Admin panel..."
Push-Location apps\admin
if (-not (Test-Path .env.local)) { Copy-Item .env.example .env.local }
npm install
npm run typecheck
Pop-Location

Write-Host "5/5 Mobile app..."
Push-Location apps\mobile
if (-not (Test-Path android)) {
    flutter create . --org pk.unmapped --project-name unmapped --platforms=android,ios
    Remove-Item test\widget_test.dart -ErrorAction SilentlyContinue  # template counter test; real tests live in test\widgets_test.dart
}
flutter pub get
flutter analyze
flutter test
Pop-Location

Write-Host "Done. API: cd services\api; .venv\Scripts\uvicorn app.main:app --reload  |  Admin: cd apps\admin; npm run dev"
