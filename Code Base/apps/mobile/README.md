# Unmapped — Mobile (Flutter)

## First-time setup
```bash
cd "Code Base/apps/mobile"
flutter create . --org pk.unmapped --project-name unmapped --platforms=android,ios   # generates android/ & ios/ only; lib/ is kept
flutter pub get
flutter analyze
flutter test
flutter run --dart-define=API_BASE_URL=http://10.0.2.2:8000/api/v1
```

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
| `API_BASE_URL` | `http://10.0.2.2:8000/api/v1` | backend |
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
State: Riverpod (no codegen). Navigation: go_router. Models are hand-written `fromJson` (tests use real API fixtures in `test/fixtures`).
