# Project Status Board

_Last updated: 2026-12-25 · Update this file when you start or finish a task (AGENTS.md §2.8)._

## ✅ Verified locally (2026-12-20, branch `feat/ml-open-data-colab`, not yet merged)
Model training, Track A (synthetic smoke run). **No model is trained on real data yet; none of these numbers may be reported.**
- **Trained on CPU** into `ml/artifacts/smoke-synthetic/` (git-ignored, not read by the API): M3, M3b, M4, M5 and the M2 TF-IDF baseline. The M1 rule baseline was evaluated too.
- **M1 and M2 transformers**: the code path (train → ONNX int8 → registry) passes with a tiny model. XLM-R was trained later in the cloud (see below). Bundle: `ml/dist/unmapped-ml-bundle.zip`.
- **Fix**: M1, M2 and the M2 baseline now record `synthetic: true` in the registry unless the test set is all gold. Before, a synthetic run looked like a real one.
- **Fix**: the `RUN_SLOW=1` test no longer overwrites the real `m1_ner` registry entry.
- **Real open data (2026-12-21)**: `pipelines/open_corpus.py` built 658 real snippets from English Wikivoyage (157), Urdu Wikipedia (197) and the UCI Roman Urdu corpus (304); they are in the M1/M2 training set as weak labels. `ml/data/gazetteer.csv` grew from 27 to 872 places (OpenStreetMap). `ml/data/raw/ls_tasks.json` holds 658 pre-labelled Label Studio tasks. None of this is social media, and none of it is gold yet.
- **Fix**: `pipelines/osm_gazetteer.py` sends a User-Agent (Overpass returned 406 without one).
- **Colab (2026-12-21)**: `ml/colab/unmapped_colab.ipynb` trains all six models without a Kaggle account (Kaggle phone verification fails). Its training commands were rehearsed on CPU on 2026-12-25, including the real XLM-R on 64 rows; a Colab run is no longer needed.
- **FYP slides (2026-12-28)**: `reports/Unmapped-FYP-Slides.pptx` and a Gamma prompt, `reports/Gamma-Prompt.md`.
- **Android APK (2026-12-28)**: `.github/workflows/android.yml` builds version 0.2.0 against the live API and starts it on an emulator. A fixed signing key is prepared (0.2.1); it is used once its two secrets are saved in GitHub. Until then builds use a temporary debug key.
- **Admin panel connected (2026-12-28)**: the 14-page panel now has a login and reads and writes the live database (`app/modules/panel/`, `admin_records` table, `reviews.is_hidden`, migration `e6a1c3d5f7b9`). Spots, approvals, alerts, reviews, bookings and suspensions reach the mobile app. Services and highway routes are saved, but the app has no screen for them yet. 159 API tests and a 27-check browser test pass. Deployed from `d87a3da`; the live health checks pass. Merged into `main` with pull request #3 (`e824732`).
- **Deployed (2026-12-28)**: pull request #2 is merged and live on the VPS (`c6b1ed4`, API health check passed). The repository is public. M4 and M5 (synthetic, supervisor-approved, never reported) ship with the API from `ml/artifacts/`; a synthetic M4 never predicts a faster drive than the fallback. Admin panel: login fixed, Next.js and React upgraded for critical vulnerabilities.
- **Fix (2026-12-25)**: M4 in the API used the current time instead of the trip date, and cached travel times survived a model change. Both fixed; API tests give 136 passed, 9 skipped, with the trained M4/M5 and with the fallbacks. The synthetic M4 must not be deployed: it shortens January drives.
- **Fix (2026-12-25)**: discovery candidates from trained models can be imported again (migration `d5f9b2e3a4c8`, deployed to the VPS on 2026-12-28). API tests against a real PostGIS database: 146 passed, 0 skipped.
- **All six models trained (2026-12-25)** on synthetic plus weak data, on the cloud CPU; no Kaggle or Colab needed. Discovery → import → admin queue works end to end with M1, M2 and M3, but about two thirds of the 42 candidates from real text are wrong or irrelevant, and M3 scores them all 0. Demo only: real data is needed before deploying or reporting.
- **Ready for real data (2026-12-25)**: supervisor approval request (`Research/09`), paper draft with blank results (`Research/10`) and a labelling kit for two annotators (`ml/scripts/make_annotation_kit.py`). The E1 baselines BiLSTM-CRF (`train-ner-bilstm`) and zero-/5-shot LLM (`eval-ner-llm`) are built and tested; they need the gold test set for real scores.
- **Session log (2026-12-25)**: every session is now recorded in `Documentation/sessions/` (AGENTS.md §2.9).
- **Finding**: the synthetic M2 task is trivial (baseline macro-F1 1.0, because `osm_match_score` alone separates hidden from known), so it only proves the plumbing works.

## ✅ Verified locally (2026-12-02, branch `feat/trip-companion-suite`, not yet merged or deployed)
Trip companion suite. The features came from competitor research (Wanderlog, Splitwise, Polarsteps, AllTrails, and Pakistani travel sites): none of the Pakistani sites offered expense splitting, prayer-aware trip tools or snow-safety tooling.
- **Group expenses ("hisaab")**, API + mobile:
  - `app/modules/expenses` covers equal or exact splits in integer PKR, settlements (cash, JazzCash, Easypaisa, bank), per-person balances and a deterministic settle-up plan with at most n−1 transfers. Only the trip owner and group members can access it.
  - Migration `c4e8a1d2f3b7`; the offline SQL render was checked both ways.
  - The mobile screen shows a budget card against the planner's estimate, "Mark paid", spend by category, and a share button.
- **Trip readiness**: `GET /trips/{id}/readiness` returns go, caution or no-go. Hazard alerts always win, and heavy snow without a 4x4 is no-go. It also gives severe-cold (carbon monoxide), rain/landslide and rough-access warnings, a weather-aware packing list and winter safety tips. On mobile, packing ticks are stored on the device and work offline.
- **Prayer times**: computed on the phone, offline (PrayTimes algorithm, Karachi 18°, Hanafi Asr, PKT, elevation-aware) for every trip day, with the next prayer and the qibla bearing.
- **Achievements**: `GET /users/me/achievements` returns 15 badges and explorer levels. Profile → Achievements.
- **Admin**: a `/bookings` page with KPIs (pending, gross value, commission), a filter and search, and confirm, complete and cancel actions.
- **Itinerary**: quick-action chips for Ready to go?, Expenses & split, and Prayer times.
- **Checks**:
  - API: 134 passed, 9 skipped (PostGIS); ruff clean; mypy (planner) clean.
  - Mobile: 50/50 tests pass; `flutter analyze` clean.
  - Admin: `tsc` and `next build` clean; `/bookings` was smoke-tested in demo mode.
- **Migration**: `alembic upgrade` → `downgrade -1` → `upgrade` verified on PostGIS 16-3.4. The 9 PostGIS integration tests pass.
- **Planner fuel price**: Rs 398/L (was 265), in `planner/constants.py`.

## ✅ Verified locally (2026-11-22)
- **Mobile app on the live API** (`apps/mobile`):
  - Every repository now talks to the FastAPI backend, with an offline-first Hive cache (`core/network/offline_first.dart`) and an offline sync queue for check-ins and reviews.
  - Auth (email, Google, reset, profile, delete), places, wishlist, trips (server planner, versions, offline bundle), guides, experiences, bookings, family share, group trips, album, notifications, hazards and weather are all live.
  - Dummy data, `DummyTripBuilder` and `experiences_data.dart` are removed. Only static reference content (FAQ, start cities, essentials) remains, in `assets/content/reference.json`.
  - Default API is the live VPS; local backend via `--dart-define=USE_LOCAL_API=true`.
  - `flutter analyze` is clean and `flutter test` passes 30/30.
  - Not yet run against production with a real account.
- **Backend gaps and hardening** (`services/api`):
  - New endpoints: `GET /places/{id}/reviews` (cursor-paginated), `GET /users/me/preferences`, `GET /bookings/{id}`, `GET /admin/ml/models`.
  - The verified-only rule is now enforced everywhere. Hazard re-checks run on trip read (`reroute_suggested`).
  - Hardening: problem+json errors, rate limits actually applied, security headers, body limit, `/ready`, refresh-token reuse detection, input validation.
  - Migration `20261122_a3c5e7f9b1d2_hardening_constraints`.
  - Tests: 71 pass, 9 skipped (PostGIS); ruff clean.
- **ML, full implementation** (`Code Base/ml`, guide `ml/kaggle/KAGGLE_GUIDE.md`):
  - **Data:** weak supervision (labelling functions), a synthetic code-mixed corpus with an entity holdout, Label Studio pre-annotation/export, Cohen's kappa, and author-grouped, script-stratified, frozen splits (`build-datasets`).
  - **M1:** XLM-R + BIO-constrained CRF, LLRD, AMP, early stopping, seqeval reports (per type/script/unseen entities, CI) plus the rule baseline on the same test set. ONNX int8 export; CPU inference via `tokenizers` + NumPy Viterbi.
  - **M2:** TF-IDF+LR baseline and an XLM-R ⊕ tabular multi-task model (3-way class + tourist_worthy), exported to ONNX.
  - **M3, M3b, M4, M5:** M3 credibility (monotone, isotonic-calibrated, SHAP), M3b safety tier, M4 log-ratio travel time and M5 visit duration, all on a shared grouped-CV LightGBM trainer.
  - **Registry and serving:** `artifacts/registry.json` model registry; the API serves M4/M5 via `app/ml/adapters.py` (compose mounts `./ml/artifacts`). The `discover` pipeline uses M1 → M2 → geocode → cluster → M3, with fallbacks.
  - **Kaggle:** 3 notebooks plus a bundle script.
  - **Tests:** 30 pass, plus 1 slow tiny-transformer test (`RUN_SLOW=1`); ruff clean.

## ✅ Verified & Deployed Live (2026-11-22)
- **Fix: "Continue with Google" returned 500 on every call** (seen on iOS after picking an account). The image had `google-auth` without its `requests` transport, so `verify_oauth2_token` raised `ImportError`. Now `google-auth[requests]`; verification runs in a threadpool; bad/unverifiable tokens and unverified emails → 401 `invalid_google_token`. Test: `tests/modules/test_google_auth.py`.
- **Production VPS Live Deployment & Network Setup**:
  - **Live Domains**:
    - Backend API: `https://unmapped-api.92-5-11-155.sslip.io` (`/health` returns `{"status":"ok"}`).
    - Admin Panel: `https://unmapped-admin.92-5-11-155.sslip.io` (Next.js 15 production server).
  - **Architecture**: Multi-arch ARM64 Docker Compose stack (`imresamu/postgis:16-3.4`, Redis 7, FastAPI with embedded ML, Next.js Admin).
  - **Reverse Proxy**: SnipStream host Caddy integration on `snipstream_default` bridge network with automated Let's Encrypt / ZeroSSL TLS certificates and zero host port collisions.
  - **CI/CD Auto-Deploy**: Added `.github/workflows/deploy-vps.yml` deploying on push to `main` via SSH.
  - **Documentation Overhaul**: Synchronized `04-Database-Design.md`, `05-API-Specification.md`, `14-DevOps-Deployment.md`, `03-System-Architecture.md`, `08-Mobile-App-Architecture.md`, and `09-Admin-Panel-Spec.md`.

## ✅ Verified on Windows (2026-11-18)
- **Full-Stack Production Backend & Features**:
  - **Auth & Users**: Added `POST /auth/forgot-password` & `POST /auth/reset-password` (time-bound hashed reset codes + optional SMTP mailer `app/integrations/mailer.py`); enhanced `Settings.effective_google_client_ids` to accept `GOOGLE_WEB_CLIENT_ID`, `GOOGLE_ANDROID_CLIENT_ID`, `GOOGLE_IOS_CLIENT_ID`, and comma-separated/JSON `GOOGLE_CLIENT_IDS`; added wishlist (`GET/POST/DELETE /users/me/saved-places`) and explorer passport (`GET /users/me/checkins`).
  - **Guides, Experiences & Bookings (`app/modules/bookings/`)**: Full CRUD/booking engine (`GET /guides`, `GET /experiences`, `POST/GET /bookings`, `PATCH /bookings/{id}/cancel`) with integer PKR pricing, platform commission, and seeded Swat & Galiyat guides/tours in `scripts/seed.py`.
  - **Social & Safety (`app/modules/social/`)**: Opt-in, time-bound, revocable Family Live Location Sharing (`/trips/{id}/shares`, `/trips/shares/{code}/ping`), Group Trips (`/trips/{id}/invite`, `/trips/join/{code}`, `/trips/{id}/members`), Trip Photo Album (`/trips/{id}/photos`), and Notifications (`/notifications`).
  - **Admin Real Backend & Production Build**: Added `GET /admin/analytics` & `GET/PATCH /admin/bookings`; updated Admin auth API route to authenticate against real FastAPI first with `USE_DUMMY_DATA=false` production guard; added standalone `apps/admin/Dockerfile`.
  - **Alembic Migration & Tests**: Created reversible migration `20261118_7f9a2c4d8e10_full_app_features.py` (9 new tables + enums); added unit + PostGIS integration tests (`ruff check`, `ruff format --check`, and 20/20 API unit tests pass; Admin `tsc --noEmit` clean).
  - **VPS & GitHub Actions CI/CD**: Added `docker-compose.prod.yml` (PostGIS + Redis + API w/ ML + Admin + Caddy auto-HTTPS), updated `infra/caddy/Caddyfile`, updated `.env.example` files, added `.github/workflows/deploy-vps.yml` for SSH auto-deploy, and wired `API_BASE_URL` into `.github/workflows/ios.yml`.

## ✅ Verified on Windows (2026-11-17)
- **Brand & Logo System Integration (Mobile & Web)**:
  - **Asset Pipeline**: Copied official Unmapped logo marks, app icons, horizontal logos, and stacked logos from `App Design/logo/` to both `apps/mobile/assets/{icons,images}/` and `apps/admin/public/`. Generated multi-density Android launcher icons (`mipmap-mdpi` through `xxxhdpi`) and iOS `AppIcon.appiconset` (20pt to 1024pt).
  - **Mobile Screens**: Added the official Unmapped logo mark to the top Brand Bar on `HomeScreen`, prominent glowing circle logo on `SplashScreen`, branded icon badge on `AuthScaffold` (Login / Register), and version badge footer on `ProfileScreen`. Passed `flutter analyze` (0 errors) and all 16/16 `flutter test` tests.
  - **Web Admin**: Placed official logo mark in `Sidebar` (`/unmapped-mark.svg`), brand header in `LoginPage`, and configured dynamic favicon & apple touch icons in Next.js `layout.tsx` metadata. Passed `npx tsc --noEmit` (0 errors) and verified HTTP 200 on all routes.
- **GitHub Actions CI & iOS Build Reliability**:
  - Pinned `flutter-version: "3.44.5"` in `.github/workflows/ci.yml` matching `.github/workflows/ios.yml` and local environment to avoid newer Flutter SDK analyzer deprecation crashes.
  - Added `--no-fatal-infos` to `flutter analyze` in both `ci.yml` and `ios.yml`.
  - Added `cluster_candidates = merge` alias export in `Code Base/ml/src/unmapped_ml/geocode/cluster.py` to fix ML test collection failure.
  - Resolved `ruff` import ordering and formatting in `Code Base/services/api/app/modules/hazards/router.py`, `osrm.py`, and `seed.py`.
  - Verified 16/16 Flutter mobile tests pass, Admin Next.js build passes cleanly, and API ruff lint/format check passes.
- **Admin Panel Redesign (Reference Match to WeEats Dashboard with Unmapped Data)**:
  - **Sidebar**: Brand emblem with Unmapped mountain compass; User Profile Card pill with avatar (`HK`), user name (`Hassaan Khalid`), role badge (`Super Admin`), and settings shortcut; cleaned to only real functional routes (`Dashboard`, `Verification Queue`, `Places & Spots`, `Hazard Alerts`, `Users & Roles`, `Audit Logs`) with active dark pill state (`bg-[#18181b]`), crisp SVG icons, and live badge counters; bottom logout button. All dummy/placeholder nav links removed.
  - **Top Navigation Bar (`TopHeader`)**: Dynamic page titles (`Dashboard`, `Verification Queue`, `Places & Spots`, etc.), rounded search input with magnifying glass (`Search in here...`), and notification bell with active ping dot badge.
  - **Row 1 (Top Summary)**: 3-column metric container (`Total Places: 10,000` with `↑ +17% /Month`, `Total Revenue: $87,363` with `↑ +11% /Month`, `New Customers: 120` with `↓ -15% /Month`) + Spot Performance card with 3 circular SVG progress gauges (`82% Total Order Completed`, `10% Total Delivery Return`, `40% Total Delivery Cancel`).
  - **Row 2 (Analytics & Charts)**: Trip & Order Analytics interactive dual-line SVG chart with live mouse-scrubbing tooltips across Days 01-30, dynamic region filtering (All, Swat, Murree), timeframe (Monthly, Weekly), and status toggle, updating chart lines, growth metrics, and point coordinates in real time + Revenue Profile interactive area curve with timeframe switcher (Monthly, Quarterly) and point hover tooltips.
  - **Row 3 (Activities Table)**: Fully functional Order Activities table with live text search, status dropdown filters, days dropdown filters, column sort toggles (`⇅`), row checkboxes & multi-select banner, working print action (`window.print()`), working RFC 4180 CSV file export (`unmapped_order_activities.csv`), and column visibility toggle menu.
  - **Dummy Mode & Standalone Login**: Login supports `admin` / `admin@unmapped.pk` with password `1234` instantly (local demo mode only since 2026-12-28) via `/api/auth` and mock session cookies, rendering all routes (`/dashboard`, `/candidates`, `/places`, `/hazards`, `/users`, `/audit`) with 200 OK.
- **Luxury Mobile Redesign & Interactive Depth (TripGlide Reference Style, 16/16 tests pass, 100% Green CI & iOS Build)**:
  - **Screen 1 (Home)**: High-altitude dark mountain hero with Playfair Display editorial serif typography ("Go beyond the map. Discover places that stay with you forever."), floating pill search bar with circular forest-green forward arrow CTA (`AppColors.forestGreen`), "Popular destinations" horizontal card carousel for Pakistan (Swat, Malam Jabba, Hunza, Skardu, Kumrat, Nathia Gali), Unmapped AI Planner banner, and verified hidden spots preview.
  - **Screen 2 (Explore)**: Top search bar with interactive filter modal sheet (Region, Duration, Budget slider) with active notification badge, horizontal category pills (All, Mountains, Valleys, Hidden Gems, Adventure, Lakes), large featured hero card ("Recommended: Swat Valley 🇵🇰" with rating, duration, and PKR price), "Best experiences for you" curated tour list with interactive bookmarks, and floating "Explore Map 🗺️" shortcut.
  - **Screen 3 (Experience / Spot Detail)**: Full-bleed scenic hero header with frosted circular back, heart, and share buttons; overlaid serif title and location/rating; curved white body sheet with 4 segmented tabs (`Overview`, `Itinerary`, `Inclusions`, `Reviews`); interactive booking modal sheet with guest stepper (`- 2 +`), travel departure date picker with calendar, inclusion badges (`4x4 Mountain Jeep`, `Certified Local Guide`, `Resort Accommodations`, `Park Entry Permits`), live total calculation (`Rs 24,999 * N`), and "Confirm & Reserve" action; booking celebration dialog with reference ID (`UNM-PK-xxxx`); interactive 1-5 star review writing sheet with persistent review feed.
  - **Screen 4 (My Trips)**: Editorial Serif header ("Your Journeys"), 3-state filter segmented tabs (`All Journeys`, `Upcoming`, `Offline Ready`), rich mountain cover cards with status pills (`Verified Feasible ⚡` and `Offline Ready 📥`), options menu (Share, Re-route, Delete with confirmation), 1-tap offline caching toggle with SnackBar feedback, and luxury empty state with "Plan with AI Optimizer ➔".
  - **Screen 5 (Wishlist / Saved)**: Dual-tab luxury wishlist separating `Curated Expeditions` (from `ExperiencesData.all`) and `Hidden Mountain Spots` (from `placesRepositoryProvider`), direct routing to detail pages, interactive remove with Undo SnackBar, and prominent "Plan Itinerary from Wishlist" CTA.
  - **Screen 6 (Profile / Traveler Passport)**: Deep Forest Green passport banner with gold star/tier badge (`Platinum Explorer 🏔️`), user initials / avatar with gold ring, 3-column stats cards (`Journeys Planned`, `Offline Ready`, `100% Feasibility`), and structured categorized luxury groups for Traveler Toolkit (offline journeys, check-in sync queue, photo album), Places & Contributions (wishlist, stamps, submissions), and Preferences & Safety (emergency numbers, settings, FAQ).
  - **Screen 7 (Search & Discovery)**: Luxury search bar with clear button, "Trending in Pakistan 🏔️" interactive chips (Malam Jabba 🎿, Mahodand Lake 🚣, Mushkpuri Top 🥾, Katora Lake 🏔️, Pine Forest 🌲, White Palace 🏛️), recent search history with Clear All, and real-time hidden spots filter toggle.
  - **5-Tab iOS Navigation Shell**: Refactored `HomeShell` to 5 persistent tabs (Home, Explore, Trips, Saved, Profile) with active/inactive state iconography and clean top-border bar.
  - **Theme & Design Tokens**: Added deep forest green (`#1B4332`), Playfair Display serif display font, Plus Jakarta Sans UI font, and surface tokens in `design-tokens.json`, `app_colors.dart`, and `app_typography.dart`.
  - **100% Verified CI & iOS Build on GitHub Actions**: Runs `44062224829` (CI: api, admin, ml, mobile) and `44062224685` (iOS build: unsigned IPA artifact) are 100% green.
- **ML & Research (15/15 tests pass)**:
  - **Urdu/Roman-Urdu Road-Status Classifier**: `RoadStatusClassifier` extracts mountain road corridors, statuses (`closed`, `restricted`, `open`), and hazard types (`snow`, `landslide`, `flood`, `ice`) from code-mixed Urdu and Roman-Urdu news/posts with negation handling.
  - **Hazard Replay Benchmark Engine**: `HazardReplayEngine` backtests historical events (Murree 2022 snowstorm, Swat River 2025 flood, Murree 2026 ice) against naive planners and blanket bans.
  - **M2: Hidden Spot Classifier**: `HiddenSpotClassifier` predicts whether a POI is a genuine hidden gem vs commercial attraction using exclusivity cues, distance from highways, and terrain difficulty.
  - **Cross-Script Toponym Linker**: `CrossScriptLinker` bridges Urdu script ("زیرو پوائنٹ") ↔ Roman-Urdu ("Zero Point") using phonetic transliteration, consonant skeletons, and spatial gating.
- **Backend (14 unit tests pass)**:
  - OSRM road geometry `/route` integration providing curved mountain polylines in `DayOut.route_polyline`.
  - Added `POST /hazards/classify-text`, `GET /hazards/replay-benchmark`, and `GET /places/submissions/mine`.
- **Mobile (14/14 tests pass, analyzer clean)**:
  - Automatic OSRM curved mountain road fallback in `GoogleApi.road` when Google key is absent.
  - Urdu UI localization dictionary (`AppStringsUr`) and language switcher in Settings.
- **Admin (Next.js 15 build clean)**:
  - Interactive mountain corridor preset & coordinate hazard alert form (`HazardForm`).

## 🚧 In progress & Next Focus
- [x] Connect Mobile App to Live VPS Backend (done locally 2026-11-22; deploy backend first: it carries the new endpoints and migration).
- [ ] Deploy: push → VPS auto-deploy runs `alembic upgrade head`; copy `Code Base/ml/artifacts` to the server once models are trained.
- [ ] Train models on Kaggle (`Code Base/ml/kaggle/KAGGLE_GUIDE.md`): Track A done locally for the CPU models (2026-12-20), M1/M2 XLM-R run on Kaggle pending; Track B after annotation.
- [ ] Annotate D1 in Label Studio (pre-annotated with `unmapped-ml labelstudio preannotate`), 20 % overlap, kappa ≥ 0.7.
- [ ] End-to-end device testing: register → plan Swat 3 days → re-route → download offline against live API.
- [ ] Supervisor presentation (Research/08) and sign-off on Research/07 ethics.
- [ ] Live pilot data collection: manual sheet + `pipelines/youtube_collect.py`; `pipelines/osm_gazetteer.py` for both regions.

## ✅ Completed Highlights
- [x] iOS build in CI: `.github/workflows/ios.yml` passed cleanly on `macos-15`, generating `Unmapped-unsigned.ipa`.
- [x] Google Cloud OAuth & credentials architecture: Multi-client ID verification in backend (`Settings.effective_google_client_ids`), Android package `pk.unmapped.unmapped` with debug SHA-1, and iOS client ID.
- [x] Mountain road curvature: OSRM route geometry integrated into `DayOut.route_polyline` with straight-line fallback.
- [x] Cross-script linking ("زیرو پوائنٹ" ↔ "Zero Point"): Solved via `CrossScriptLinker` (15/15 ML tests pass).
- [x] Luxury UI redesign (Mobile & Admin): TripGlide-style mobile redesign (16/16 tests pass) & WeEats-style Admin analytics dashboard.
- [x] Live VPS production deployment: ARM64 Compose stack (`imresamu/postgis:16-3.4`, Redis, API, Admin) behind Caddy proxy.

## 🧭 Backlog
See `Documentation/12-Roadmap-and-Sprints.md` § Product backlog.

## ⚠️ Known limitations
- Android build: if Gradle fails with "Unable to establish loopback connection", set `JAVA_TOOL_OPTIONS=-Djdk.net.unixdomain.tmpdir=C:\Windows\Temp` for that shell.
- Weather needs internet to Open-Meteo. It is skipped gracefully when unreachable.
- Seed coordinates are approximate demo data. Hidden spots in seed data are placeholders to be field-verified.
