/// Build-time environment. Pass values with --dart-define, e.g.
///   flutter run --dart-define=API_BASE_URL=http://10.0.2.2:8000/api/v1
abstract final class Env {
  /// The hosted backend. Used by every build unless API_BASE_URL or USE_LOCAL_API says otherwise.
  static const liveApiBaseUrl = 'https://unmapped-api.92-5-11-155.sslip.io/api/v1';

  /// A backend running on the developer machine. 10.0.2.2 = the host machine from the Android emulator
  /// (use your LAN IP for a physical phone, or http://localhost:8000/api/v1 for iOS simulator / desktop).
  static const localApiBaseUrl = 'http://10.0.2.2:8000/api/v1';

  static const _apiOverride = String.fromEnvironment('API_BASE_URL');

  /// --dart-define=USE_LOCAL_API=true points the app at [localApiBaseUrl] (ignored in the prod flavor).
  static const _useLocalApi = bool.fromEnvironment('USE_LOCAL_API');

  /// Resolution order: explicit API_BASE_URL → USE_LOCAL_API (non-prod only) → live VPS.
  static String get apiBaseUrl {
    if (_apiOverride.isNotEmpty) return _apiOverride;
    if (_useLocalApi && !isProd) return localApiBaseUrl;
    return liveApiBaseUrl;
  }

  /// Raster tile template. OSM's public server is for development only —
  /// use MapTiler / self-hosted tiles in production (see Documentation/14).
  static const mapTileUrl = String.fromEnvironment(
    'MAP_TILE_URL',
    defaultValue: 'https://tile.openstreetmap.org/{z}/{x}/{y}.png',
  );

  /// Bulk tile download for offline trips. Keep false with the public OSM server
  /// (its usage policy forbids prefetching); enable only with your own/paid tile host.
  static const allowTilePrefetch = bool.fromEnvironment('ALLOW_TILE_PREFETCH');

  /// Google keys come from secrets.json: flutter run --dart-define-from-file=secrets.json
  /// Without a Maps key the app uses the OSM map and the bundled reference lists.
  static const googleMapsKey = String.fromEnvironment('GOOGLE_MAPS_API_KEY');
  static const googleAndroidCert = String.fromEnvironment('GOOGLE_ANDROID_CERT');
  static const googleWebClientId = String.fromEnvironment('GOOGLE_WEB_CLIENT_ID');
  static const googleIosClientId = String.fromEnvironment('GOOGLE_IOS_CLIENT_ID');
  static bool get hasGoogleMaps => googleMapsKey.isNotEmpty;

  static const flavor = String.fromEnvironment('FLAVOR', defaultValue: 'dev');
  static bool get isProd => flavor == 'prod';
}
