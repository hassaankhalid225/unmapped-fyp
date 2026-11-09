/// Every backend path in one place (relative to Env.apiBaseUrl).
abstract final class ApiEndpoints {
  // auth
  static const register = '/auth/register';
  static const login = '/auth/login';
  static const google = '/auth/google';
  static const refresh = '/auth/refresh';
  static const logout = '/auth/logout';

  // users
  static const me = '/users/me';
  static const myPreferences = '/users/me/preferences';

  // regions & places
  static const regions = '/regions';
  static const places = '/places';
  static const placesNearby = '/places/nearby';
  static const placeSubmissions = '/places/submissions';
  static String place(String id) => '/places/$id';
  static String placeCheckins(String id) => '/places/$id/checkins';
  static String placeReviews(String id) => '/places/$id/reviews';

  // trips
  static const trips = '/trips';
  static String trip(String id) => '/trips/$id';
  static String tripReroute(String id) => '/trips/$id/reroute';
  static String tripVersions(String id) => '/trips/$id/versions';
  static String tripRestore(String id, int v) => '/trips/$id/versions/$v/restore';
  static String tripOffline(String id) => '/trips/$id/offline-bundle';

  // hazards & weather
  static const hazardsActive = '/hazards/active';
  static const weatherDaily = '/weather/daily';
}
