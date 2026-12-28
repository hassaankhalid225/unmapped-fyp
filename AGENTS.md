# AGENTS.md — Operating Manual for Developers & AI Agents

Read this file before you change anything in this project. It explains what the product is,
where each piece lives, the rules every change must follow, and how to pick up the next task.

---

## 1. Product in 60 seconds

**Unmapped** is an AI travel planner for Pakistan (MVP regions: **Swat/Malam Jabba** and
**Murree/Galiyat**). A user enters a start point, a destination and the number of days.
The app returns a **feasible day-by-day itinerary** shown on a map and as place cards. The
itinerary includes **verified hidden spots** that Google Maps does not know about.

It is three things at once:
1. **FYP** for University of Sargodha. The university requires a real product, a research gap, and a self-built ML model, not an API wrapper.
2. **Research paper.** Paper 1: hidden-spot discovery and verification from code-mixed Urdu/Roman-Urdu social media.
3. **SaaS product.** Revenue comes from guide/jeep/hotel booking commission, sponsored listings and B2B data.

Source of truth for scope: `Documentation/01-PRD.md`. Source of truth for requirements: `Documentation/02-SRS.md`.

## 2. Non-negotiable rules

1. **LLMs never decide coordinates or the final itinerary.** An LLM may only parse text, help with labelling, or write descriptions. Coordinates come from the geocoder and verification. The plan comes from the optimizer (`services/api/app/planner`).
2. **Every config value lives in one place per app** (see §4). No magic strings, colors, URLs, durations or keys inside widgets, routes or services.
3. **Feature modules are self-contained.** A feature may import from `core/` and `shared/`. It must never import another feature's internals. Go through its public service or repository instead.
4. **Offline-first on mobile.** A saved itinerary must open without network access.
5. **Safety before discovery.** A spot with `verification_status != verified` is never shown in a generated itinerary. Hazard alerts always override the plan.
6. **Privacy.** Location sharing is opt-in, time-bound and revocable. Raw social-media author IDs are never stored. They are hashed (`Documentation/10-Security-Privacy.md`).
7. **Tests with logic.** Planner, ML pre-processing and services need unit tests. UI needs at least widget smoke tests.
8. **Update `PROJECT-STATUS.md`** when you start or finish a task.
9. **Log every session** in `Documentation/sessions/`, local or cloud. Read the latest entry before you start. Keep one file per session, and after each request add the prompt and a compact summary of the response. English only: translate Urdu and Roman Urdu. No secrets or personal data. Format and rules: `Documentation/sessions/README.md`.

## 3. Repository map

```
Code Base/
├── apps/
│   ├── mobile/                 Flutter traveller app
│   │   └── lib/
│   │       ├── main.dart / app.dart
│   │       ├── core/           config, constants, theme, network, router, storage, utils, widgets
│   │       └── features/<name>/{data,domain,presentation}
│   └── admin/                  Next.js admin panel
│       └── src/{app,components,config,lib,features}
├── services/
│   └── api/                    FastAPI backend
│       └── app/
│           ├── core/           settings, security, logging, errors
│           ├── db/             engine, session, base model
│           ├── modules/<name>/ router.py · schemas.py · models.py · service.py · repository.py
│           ├── planner/        itinerary optimizer (pure Python, unit-tested)
│           └── ml/             inference adapters → calls `Code Base/ml` models
├── ml/                         training code, configs, model cards
├── pipelines/                  ingestion jobs (posts, OSM, hazard advisories)
├── infra/                      docker, osrm, scripts
└── .github/workflows/          CI
```

## 4. Where to change things (single sources of truth)

| You want to change … | Edit only this |
|---|---|
| App name, tagline, support email (mobile) | `apps/mobile/lib/core/constants/app_constants.dart` |
| API base URL / env (mobile) | `apps/mobile/lib/core/config/env.dart` (via `--dart-define`) |
| API endpoint paths (mobile) | `apps/mobile/lib/core/constants/api_endpoints.dart` |
| Colors, spacing, radii, typography (mobile) | `apps/mobile/lib/core/theme/*` (generated from `App Design/design-tokens.json`) |
| Route names/paths (mobile) | `apps/mobile/lib/core/router/route_names.dart` |
| UI copy (mobile) | `apps/mobile/lib/core/constants/app_strings.dart` |
| Storage keys (mobile) | `apps/mobile/lib/core/constants/storage_keys.dart` |
| Backend settings, secrets, limits | `services/api/app/core/config.py` + `.env` |
| Planner tuning (daily hours, speeds, weights) | `services/api/app/planner/constants.py` |
| Admin nav, roles, permissions | `apps/admin/src/lib/constants.ts` |
| ML hyper-parameters | `ml/configs/*.yaml` |
| Design tokens (all apps) | `App Design/design-tokens.json` |

## 5. How to add a feature

**Backend (FastAPI):**
1. `cp -r app/modules/_template app/modules/<feature>`.
2. Define `models.py` (SQLAlchemy), `schemas.py` (Pydantic), `repository.py` (DB only), `service.py` (business logic), `router.py` (HTTP only).
3. Register the router in `app/api/router.py`.
4. Add an Alembic migration: `make api-migration m="add <feature>"`.
5. Add tests in `tests/modules/test_<feature>.py`.

**Mobile (Flutter):**
1. Create `lib/features/<feature>/{data/{models,datasources,repositories},domain,presentation/{screens,widgets,providers}}`.
2. Put the endpoint in `api_endpoints.dart` and the route in `route_names.dart` + `app_router.dart`.
3. Expose state with Riverpod providers. Screens are thin and widgets are small and reusable.
4. Strings go in `app_strings.dart`. Never use hardcoded `Color(0x…)`. Use `AppColors` / `Theme.of(context)`.

**Admin (Next.js):** connected to the backend, with login (admin and moderator only). Add a page under `src/app/(admin)/<feature>/page.tsx` and a nav item in `src/lib/constants.ts`. Data goes through the store (`components/providers/admin-store-provider.tsx`) and is mapped in `src/lib/panel-state.ts`; browser code never holds a token. Backend side: `app/modules/panel/`; details without a column of their own go in `admin_records`.

## 6. Commands

```bash
cd "Code Base"
make up | down | logs            # docker stack
make api-dev                     # uvicorn reload
make api-test                    # pytest
make api-lint                    # ruff + mypy
make api-migrate                 # alembic upgrade head
make mobile-get | mobile-test | mobile-analyze
make admin-dev | admin-build
make ml-train-ner                # see ml/README.md
```

## 7. Conventions

- **Git:** trunk-based. Branches are `feat/<scope>-<desc>`, `fix/…`, `docs/…`. Use Conventional Commits (`feat(planner): add re-route stability constraint`).
- **Python:** 3.11+, ruff, mypy (strict for `planner/`), type hints everywhere, async DB.
- **Dart:** `flutter_lints` + `analysis_options.yaml`, `const` constructors, no `print` (use `AppLogger`).
- **TS:** strict mode, ESLint, server components by default.
- **IDs:** UUID v7 (`uuid7()`) for every table.
- **Time:** store UTC, display `Asia/Karachi`.
- **Money:** integer PKR (paisa not needed).
- **Units:** metres, seconds, km/h internally. Format only in UI.

## 8. Definition of Done

- [ ] Code follows §2 and §4.
- [ ] Tests added/updated and green (`make api-test`, `flutter test`).
- [ ] Lint clean.
- [ ] API change reflected in `Documentation/05-API-Specification.md`.
- [ ] DB change has a migration and is reflected in `Documentation/04-Database-Design.md`.
- [ ] `PROJECT-STATUS.md` updated.
- [ ] Session log updated (`Documentation/sessions/`).

## 9. Key documents

| Need | Read |
|---|---|
| What & why | `Documentation/01-PRD.md` |
| Exact requirements (FR/NFR IDs) | `Documentation/02-SRS.md` |
| System design | `Documentation/03-System-Architecture.md` |
| Tables & ERD | `Documentation/04-Database-Design.md` |
| Endpoints | `Documentation/05-API-Specification.md` |
| ML models | `Documentation/06-ML-System-Design.md` |
| Optimizer algorithm | `Documentation/07-Itinerary-Optimizer-Design.md` |
| Research angle | `Research/03-Research-Gaps.md`, `Research/04-Paper-Plan.md` |
| Labelling data | `Research/05-Dataset-Annotation-Guidelines.md` |
| UI | `App Design/01-Design-System.md`, `App Design/04-Screen-Specs.md` |
| Why a decision was made | `Documentation/adr/` |
| What earlier sessions did | `Documentation/sessions/` |
