/// Build-time environment. Pass values with --dart-define, e.g.
/// flutter run --dart-define=API_BASE_URL=https://api.unmapped.pk/api/v1
abstract final class Env {
  /// 10.0.2.2 = host machine from the Android emulator.
  static const apiBaseUrl = String.fromEnvironment(
    'API_BASE_URL',
    defaultValue: 'http://10.0.2.2:8000/api/v1',
  );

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
  /// Until a key is set the app uses the OSM map and local dummy results.
  static const googleMapsKey = String.fromEnvironment('GOOGLE_MAPS_API_KEY');
  static const googleAndroidCert = String.fromEnvironment('GOOGLE_ANDROID_CERT');
  static const googleWebClientId = String.fromEnvironment('GOOGLE_WEB_CLIENT_ID');
  static const googleIosClientId = String.fromEnvironment('GOOGLE_IOS_CLIENT_ID');
  static bool get hasGoogleMaps => googleMapsKey.isNotEmpty;

  static const flavor = String.fromEnvironment('FLAVOR', defaultValue: 'dev');
  static bool get isProd => flavor == 'prod';
}
