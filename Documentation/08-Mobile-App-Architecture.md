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
| Data | Store | When |
|---|---|---|
| Access/refresh tokens | `flutter_secure_storage` | login/refresh |
| Settings (onboarding) | Hive `settings` | — |
| Trip bundle (itinerary + places + alerts + emergency numbers) | Hive `offline_trips` | "Download for offline" |
| Map tiles for trip bbox (z 8–15) | files `<support>/tiles/z/x/y.png` | same, only if `ALLOW_TILE_PREFETCH` |
| Check-ins made offline | Hive `sync_queue` | flushed by `PlacesRepository.flushQueue()` |

## 6. Screens (MVP)
Splash · Onboarding (3) · Login · Register · Explore (home) · Plan trip · Itinerary (map + day chips + stop cards + re-route sheet + budget + alerts) · Place detail (facts, navigate, I visited) · My trips · Profile.
Specs: `App Design/04-Screen-Specs.md`.

## 7. Performance budget
| Metric | Target |
|---|---|
| Cold start (mid Android) | < 2.5 s |
| Itinerary screen first paint after data | < 300 ms |
| Frame build | < 8 ms (60 fps) |
| APK size (arm64, release) | < 25 MB |

Use `flutter run --profile` with DevTools. Also build with `--split-per-abi --obfuscate --split-debug-info=build/symbols`.

## 8. Backlog (mobile)
- Road-following polylines (backend to return OSRM route geometry per leg).
- Marker clustering when > 100 markers (`flutter_map_marker_cluster`).
- Urdu localisation (ARB files from `app_strings.dart`).
- Sentry crash reporting.
- Phase 2: family share, group trips, on-device photo albums (`photo_manager`, EXIF GPS → nearest visited place; images never uploaded).
