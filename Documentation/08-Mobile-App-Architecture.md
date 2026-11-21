# Mobile App Architecture (Flutter)

## 1. Principles
1. **Feature-first, layered.** `features/<name>/{data, presentation}`. The data layer holds models and repositories. Presentation holds providers, screens and widgets. A `domain/` folder is added only when a feature gets real business rules on the client.
2. **One source of truth per concern** (AGENTS.md §4): `core/constants`, `core/theme`, `core/config/env.dart`, `core/router/route_names.dart`.
3. **Offline-first.** Repositories try the network, then fall back to the Hive cache. Writes made offline go to a sync queue with idempotency keys.
4. **Fast by default.** `const` widgets, `select()` on providers, cached images with `memCacheWidth`, slivers for long lists, no work in `build()`.

## 2. Layers

```mermaid
flowchart TB
  UI[Screens & widgets] --> P[Riverpod providers / Notifiers]
  P --> R[Repositories]
  R --> API[ApiClient → Dio + AuthInterceptor]
  R --> LC[LocalCache — Hive]
  R --> SS[SecureStore — tokens]
  R --> OT[OfflineTiles — disk]
```

| Layer | Files | Rules |
|---|---|---|
| UI | `presentation/screens`, `presentation/widgets` | No HTTP and no storage. Read providers, call notifier methods |
| State | `presentation/providers` | `Notifier` / `AsyncNotifier` / `FutureProvider`. No `BuildContext` |
| Data | `data/*_repository.dart`, `data/*_models.dart` | Only place that talks to `ApiClient` / cache. Throws `ApiException` |
| Core | `core/**` | Shared infrastructure. Never imports `features/` |

## 3. Navigation
`go_router` with an auth-aware `redirect`:
- `unknown` → splash, while the session is restored from secure storage.
- `unauthenticated` → onboarding (first run) → login.
- `authenticated` → bottom-nav shell (`Explore · Trips · Profile`) via `StatefulShellRoute.indexedStack`, so each tab keeps its state.
- Full-screen routes: `/plan`, `/trip/:id`, `/place/:id`.

## 4. Networking
- `dioProvider` sets the base URL and timeouts from `Env` and `AppConstants`.
- `AuthInterceptor` (queued) adds the bearer token. On a 401 it refreshes once with a separate Dio instance, retries the request, and on failure clears tokens and bumps `sessionExpiredProvider`, which logs the user out.
- `ApiClient` turns every `DioException` into an `ApiException(message, code, statusCode)`. `isOffline` drives the offline fallbacks.

## 5. Offline
All reads are network-first through `OfflineFirst` (`core/network/offline_first.dart`): a good response is written to
Hive `api_cache`; on no signal (or a 5xx) the cached copy is returned. User-scoped providers watch `currentUserIdProvider`
so they reset on logout, and logout clears every account box.

| Data | Store | When |
|---|---|---|
| Access/refresh tokens | `flutter_secure_storage` | login/refresh (a refresh failing for lack of signal does not log out) |
| Settings (onboarding, device toggles, saved experiences) | Hive `settings` | — |
| Last API responses (regions, places, trips, wishlist, passport, guides, experiences, bookings, notifications…) | Hive `api_cache` | every successful read |
| Trip bundle (itinerary + places + alerts + emergency numbers) | Hive `offline_trips` | "Download for offline" (`GET /trips/{id}/offline-bundle`) |
| Map tiles for trip bbox (z 8–15) | files `<support>/tiles/z/x/y.png` | same, only if `ALLOW_TILE_PREFETCH` |
| Check-ins and reviews made offline | Hive `sync_queue` (+ `Idempotency-Key`) | flushed by `PlacesRepository.flushQueue()` on sign-in, resume, every minute, or Profile → Sync |

The app never builds itineraries: `POST /trips` (server planner) creates them; re-route, versions and restore are server calls.
Static reference content (FAQ, start cities, offline essentials) lives in `assets/content/reference.json`.

## 6. Screens (Implemented Luxury Architecture)
5-Tab persistent navigation shell (`Home · Explore · Trips · Saved · Profile`) plus full-screen flows:
1. **Home Screen**: High-altitude dark mountain hero with Playfair Display editorial typography, floating search pill with forest-green forward CTA, Pakistan destination carousel (Swat, Malam Jabba, Hunza, Skardu, Kumrat, Nathia Gali), AI itinerary planner card, and verified hidden spots preview.
2. **Explore Screen**: Category tabs (All, Mountains, Valleys, Hidden Gems, Adventure, Lakes), interactive filter modal sheet (Region, Duration, Budget slider), featured tour package cards, and floating Explore Map shortcut.
3. **Experience / Spot Detail**: Scenic hero with frosted floating back/heart/share buttons, 4 segmented tabs (`Overview`, `Itinerary`, `Inclusions`, `Reviews`), interactive booking modal with guest stepper, calendar date picker, inclusion badges, PKR calculation, booking confirmation dialog, and 1-5 star review writing sheet.
4. **My Trips**: Editorial serif header ("Your Journeys"), 3-state filter (`All Journeys`, `Upcoming`, `Offline Ready`), status pills (`Verified Feasible ⚡` and `Offline Ready 📥`), options menu (Share, Re-route, Delete), and 1-tap offline caching.
5. **Saved / Wishlist**: Dual-tab wishlist (`Curated Expeditions` and `Hidden Mountain Spots`), direct routing, undo removal SnackBar, and "Plan Itinerary from Wishlist" CTA.
6. **Profile / Traveler Passport**: Deep Forest Green passport banner with gold star tier badge (`Platinum Explorer 🏔️`), traveler toolkit (offline journeys, check-in sync queue, photo albums), check-in stamps, emergency SOS numbers, and preferences.
7. **Search & Discovery**: Real-time search, "Trending in Pakistan" chips (Malam Jabba, Mahodand Lake, Mushkpuri Top, Katora Lake), recent search history, and hidden spots filter toggle.
8. **Social & Safety**:
   - Family Live Location sharing: time-bound, opt-in link generation and real-time battery/GPS heartbeat ping.
   - Group Trips: 8-character code generation and instant member join.
   - Trip Photo Album: synchronized photo gallery.
9. **Urdu Localisation**: Full Urdu UI dictionary (`AppStringsUr`) with runtime language switcher in Settings.

## 7. Performance budget
| Metric | Target |
|---|---|
| Cold start (mid Android) | < 2.5 s |
| Itinerary screen first paint after data | < 300 ms |
| Frame build | < 8 ms (60 fps) |
| APK size (arm64, release) | < 25 MB |

Use `flutter run --profile` with DevTools. Also build with `--split-per-abi --obfuscate --split-debug-info=build/symbols`.

## 8. Status & Backlog (mobile)
- [x] Road-following polylines (OSRM curved route geometry per leg with straight-line fallback).
- [x] Urdu localisation (`AppStringsUr` and language switcher).
- [x] Luxury responsive design system (deep forest green `#1B4332`, Playfair Display & Plus Jakarta Sans typography).
- [x] Offline-first Hive cache & sync queue for check-ins and downloaded bundles.
- [ ] Marker clustering when > 100 markers (`flutter_map_marker_cluster`).
- [ ] Sentry crash reporting.
