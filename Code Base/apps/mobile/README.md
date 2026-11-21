# Unmapped — Mobile (Flutter)

## First-time setup
```bash
cd "Code Base/apps/mobile"
flutter create . --org pk.unmapped --project-name unmapped --platforms=android,ios   # generates android/ & ios/ only; lib/ is kept
flutter pub get
flutter analyze
flutter test
flutter run                                   # talks to the live API (default)
```

## Which backend?
| Run | API |
|---|---|
| `flutter run` | live VPS `https://unmapped-api.92-5-11-155.sslip.io/api/v1` (default, and always for `FLAVOR=prod`) |
| `flutter run --dart-define=USE_LOCAL_API=true` | local backend at `http://10.0.2.2:8000/api/v1` (Android emulator → host; dev flavor only) |
| `flutter run --dart-define=API_BASE_URL=http://192.168.1.20:8000/api/v1` | any explicit URL (physical phone on LAN, iOS simulator `http://localhost:8000/api/v1`) |

Start the local backend with `cd "Code Base" && make up && make api-dev`. Google sign-in needs
`--dart-define-from-file=secrets.json` with `GOOGLE_WEB_CLIENT_ID` (and `GOOGLE_IOS_CLIENT_ID` on iOS).

### Platform permissions (add once after `flutter create`)
**Android** — `android/app/src/main/AndroidManifest.xml` (inside `<manifest>`):
```xml
<uses-permission android:name="android.permission.INTERNET"/>
<uses-permission android:name="android.permission.ACCESS_FINE_LOCATION"/>
<uses-permission android:name="android.permission.ACCESS_COARSE_LOCATION"/>
```
For a local HTTP backend in debug, add `android:usesCleartextTraffic="true"` to `<application>` in `android/app/src/debug/AndroidManifest.xml`.

**iOS** — `ios/Runner/Info.plist`:
```xml
<key>NSLocationWhenInUseUsageDescription</key>
<string>Used to start your trip from where you are and to verify "I visited" check-ins.</string>
```

## Build-time config (`--dart-define`)
| Key | Default | Purpose |
|---|---|---|
| `API_BASE_URL` | live VPS URL | backend (overrides everything) |
| `USE_LOCAL_API` | `false` | `true` → `http://10.0.2.2:8000/api/v1` (ignored when `FLAVOR=prod`) |
| `MAP_TILE_URL` | OSM public tiles (dev only) | use MapTiler/self-hosted in prod |
| `ALLOW_TILE_PREFETCH` | `false` | offline tile download (only with a host that permits it) |
| `FLAVOR` | `dev` | `prod` disables network logging |

## Structure
```
lib/
  main.dart · app.dart
  core/
    config/env.dart              build-time env
    constants/                   app_constants · api_endpoints · app_strings · app_enums · storage_keys · asset_paths
    theme/                       app_colors · app_spacing (+radius) · app_typography · app_theme   ← from App Design/design-tokens.json
    network/                     dio_client (auth + refresh interceptor) · api_client · api_exception
    storage/                     secure_store (tokens) · local_cache (Hive: settings, offline trips, sync queue)
    router/                      route_names · app_router (auth redirect, bottom-nav shell)
    utils/ · widgets/            formatters, logger · buttons, state views, badges, place image
  shared/models/                 json helpers · place
  features/
    auth/        data · presentation (controller, splash/login/register)
    onboarding/  presentation
    home/        presentation (shell, explore)
    trips/       data (models, repository) · presentation (providers, plan, itinerary, my trips, widgets)
    places/      data · presentation (detail, check-in)
    offline/     data (tile store + offline-first tile provider)
    profile/     presentation
```
## Data layer (offline-first)
- Every repository talks to the API through `ApiClient`; reads go through `OfflineFirst` (network first, last good
  response cached in the Hive `api_cache` box, served when offline or the server is down).
- Downloaded trips are full `/trips/{id}/offline-bundle` copies in Hive `offline_trips` and open with no network.
- Check-ins and reviews made offline go to the Hive `sync_queue` with an `Idempotency-Key` and are flushed after sign-in,
  on app resume, every minute while pending, and from Profile → Sync.
- `assets/content/reference.json` is static reference content (FAQ, start cities, offline essentials list) — not API data.
- Logout clears tokens, the API cache, offline trips and the queue. Old local-only builds' `dummy_*`/`user_data` keys are
  removed on first launch (`LocalCache.migrate`).

State: Riverpod (no codegen). Navigation: go_router. Models are hand-written `fromJson` (tests use real API fixtures in `test/fixtures`).
