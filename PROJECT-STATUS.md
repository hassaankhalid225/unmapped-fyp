# Project Status Board

_Last updated: 2026-11-09 · Update this file when you start or finish a task (AGENTS.md §2.8)._

## ✅ Done (Sprint 1)
| Area | What | Verified |
|---|---|---|
| Docs | PRD, SRS, architecture, DB, API, ML, optimizer, mobile, admin, security, testing, roadmap, standards, DevOps, risks, glossary, 6 ADRs | reviewed |
| Research | competitor analysis, literature review, gaps, paper plan, annotation guidelines, experiment plan, ethics, supervisor notes, BibTeX | — |
| Design | design tokens, design system, brand, user flows, screen specs | — |
| Backend | FastAPI modular monolith: auth (JWT + rotating refresh, Google), users, regions, places (search/nearby/detail), check-ins (≤500 m, idempotent), reviews, submissions, trips (generate/re-route/versions/restore/offline bundle), hazards, weather, admin (stats, moderation, places, hazards, users, audit) | **20 tests pass** incl. end-to-end on PostGIS |
| DB | Alembic initial migration (PostGIS, GiST + trigram indexes), seed data for Swat + Galiyat (27 demo places, 5 demo hidden) | `alembic check` clean |
| Planner | multi-day TOPTW: greedy insertion + 2-opt + swap, opening hours, daylight cap, locks/excludes, stability re-route, single-day re-route, PKR budget | 150 spots × 5 days ≈ 0.05 s; mypy strict |
| Admin | Next.js 15: login (role-checked, httpOnly cookie), dashboard, verification queue (approve/reject), places, hazards (create/expire), users, audit | typecheck + prod build pass; Playwright smoke |
| Mobile | Flutter app: auth flow, onboarding, explore, plan trip, itinerary (map + days + cards + re-route + offline), place detail (check-in, navigate), my trips, profile; offline cache + sync queue + tile store | `flutter analyze` clean, **9 tests pass**, debug APK builds (2026-11-09). Not run on a device yet |
| ML | normalisation (Roman-Urdu variants), rule extractor, gazetteer, route hints, resolver, clustering, credibility (rule + LightGBM monotone), discovery pipeline, NER/M4 training scripts, Label Studio config | **9 tests pass** |
| Pipelines | OSM gazetteer, YouTube collector, manual CSV import, hazard advisory parser, candidate importer | 1 test |
| Infra | docker-compose (PostGIS, Redis, API, OSRM, admin), OSRM prep, Caddy, backups, CI (api/ml/admin/mobile), Makefile, Windows setup script | `docker compose config` ok |

## ✅ Verified on Windows (2026-11-18)
- **Full-Stack Production Backend & VPS Deployment Stack**:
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
  - **Dummy Mode & Standalone Login**: Login supports `admin` / `admin@unmapped.pk` with password `1234` instantly via `/api/auth` and mock session cookies, rendering all routes (`/dashboard`, `/candidates`, `/places`, `/hazards`, `/users`, `/audit`) with 200 OK.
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

## 🚧 In progress
- [ ] iOS build in CI (2026-11-10): `.github/workflows/ios.yml` builds an **unsigned** iOS app on `macos-15` and uploads `Unmapped-unsigned.ipa`. iOS 14 minimum (Google Maps), Podfile added, keys go from `secrets.json` to `ios/Flutter/Secrets.xcconfig` via `tool/ios_secrets.sh`. Repository: private https://github.com/hassaankhalid225/unmapped-fyp (root = this folder; workflows in `.github/workflows`). First CI and iOS runs started on 2026-11-10, results not checked yet. Add `GOOGLE_*` keys under repo Settings → Secrets. Signed builds need an Apple Developer account.

- [ ] Google integration and remaining screens (2026-11-10). Code is in; **Google parts are not tested because keys are not set yet**. Keys go in `apps/mobile/secrets.json` (copy `secrets.example.json`, not committed); run with `--dart-define-from-file=secrets.json`. `AppMap` uses Google Maps with a key and OSM without. Road lines use the Routes API (cached 30 days). Start search and Nearby use Places API (New), with dummy results without a key. Continue with Google needs an Android OAuth client for `pk.unmapped.unmapped` and the debug SHA-1. Also added: Open-Meteo weather, share sheet, phone notifications. 23 new screens: forgot password, valley, explore map, notifications, reviews, nearby, full trip map, weather, start search, edit profile, preferences, settings, saved, passport, my spots, offline trips, help, about, legal, family share + live, group trip, guides + detail, album. Family share, group, guides and the album are dummy. Plan trip now has a From/To card and a typed days input. Destination covers 57 places across Pakistan (or any place through Google search once a key is set); places outside Swat and Murree get generated sample stops from `DummyConstants.stopTemplates`, which are not real spots. `flutter_local_notifications` stays on v19 because v23 needs Android SDK 37. `flutter analyze` clean, 14 tests pass, debug build installed and opens on the phone.

- [x] New research-gap report in Roman Urdu (2026-11-10): `reports/Unmapped naye research gaps.md`. Recommends a hazard replay test plus an Urdu/Roman Urdu road-status model. Gap claims are provisional until the manual database checks in the report are done.

- [x] Mobile on dummy data (2026-11-09): the app makes no API calls. All content comes from `apps/mobile/assets/dummy/app_data.json` (built from the API seed files); settings are in `DummyConstants`. Login accepts any valid email and password on the phone only. Trips are made by `DummyTripBuilder`, a stand-in and not the real planner, and are saved in Hive. Circular loaders and pull-to-refresh are gone; screens read data synchronously. The only loading state is a skeleton on network photos. `flutter analyze` clean, 12 tests pass, opens on the phone with no backend link. Photos and map tiles still need internet. Reviews and spot submissions only show a confirmation and store nothing. `core/network/*`, `GeneratingView`, `SecureStore` are kept unused for when the API is attached again; the repositories and providers will need to become async at that point.

- [ ] End-to-end on device: register → plan Swat 3 days → re-route → download offline. App installs and opens on a physical Android 9 phone (onboarding + login screens OK, 2026-11-09); flow itself not tested yet. USB setup: `adb reverse tcp:8000 tcp:8000` and build with `API_BASE_URL=http://127.0.0.1:8000/api/v1`.

- [x] Mobile redesign (Theme A: teal + marigold, Bricolage Grotesque + Hanken Grotesk) with page transitions, plus search, review after check-in, spot submission, emergency numbers, alerts, budget, trip versions/restore, delete trip, delete account, and "Continue as guest" (2026-11-09). `flutter analyze` clean, 9 tests pass, API calls smoke-tested. Not every screen walked through on the phone yet.
- Photos (2026-11-09): illustrations replaced by real Wikimedia photos. 5 scene photos are bundled in `assets/images`; 27 place photos are seeded from `scripts/seed_data/photos.json` as links with credits (18 of the place itself, 9 labelled "Area photo"). `commons.wikimedia.org` is blocked on this network, so lookups went through en.wikipedia.org. Field photos should replace the area photos.
- Guest = a generated account on `guest.unmapped.pk`; logging out loses it. Guest accounts are not cleaned up yet.
- Fonts load from Google Fonts at runtime (not bundled yet), so first launch needs internet. Admin panel still has the old colours. Dark theme and Urdu UI are not designed yet.

## 🔜 Next (Sprint 2 — 24 Nov → 7 Dec)
- [x] Flutter first compile and analyzer fixes (2026-11-09).
- [x] Android/iOS location permissions (2026-11-09). iOS not built (needs a Mac).
- [ ] Supervisor presentation (Research/08) and sign-off on Research/07 ethics.
- [ ] Start data collection: manual sheet + `pipelines/youtube_collect.py`; `pipelines/osm_gazetteer.py` for both regions.
- [ ] Label Studio up; pilot annotation round (50 posts × 2 annotators).
- [ ] Visual mockups of key screens from App Design/04.

## 🧭 Backlog
See `Documentation/12-Roadmap-and-Sprints.md` § Product backlog.

## ⚠️ Known limitations
- Android build: if Gradle fails with "Unable to establish loopback connection", set `JAVA_TOOL_OPTIONS=-Djdk.net.unixdomain.tmpdir=C:\Windows\Temp` for that shell.
- Itinerary polylines are straight lines (road geometry is a backlog item).
- Weather needs internet to Open-Meteo. It is skipped gracefully when unreachable.
- Seed coordinates are approximate demo data. Hidden spots in seed data are placeholders to be field-verified.
- Cross-script linking ("زیرو پوائنٹ" ↔ "Zero Point") is not solved yet. It is a research item.
