/// Every backend path in one place (relative to Env.apiBaseUrl).
abstract final class ApiEndpoints {
  // auth
  static const register = '/auth/register';
  static const login = '/auth/login';
  static const google = '/auth/google';
  static const refresh = '/auth/refresh';
  static const logout = '/auth/logout';
  static const forgotPassword = '/auth/forgot-password';
  static const resetPassword = '/auth/reset-password';

  // users
  static const me = '/users/me';
  static const myPreferences = '/users/me/preferences';
  static const savedPlaces = '/users/me/saved-places';
  static String savedPlace(String placeId) => '/users/me/saved-places/$placeId';
  static const myCheckins = '/users/me/checkins';
  static const myAchievements = '/users/me/achievements';

  // regions & places
  static const regions = '/regions';
  static const places = '/places';
  static const placesNearby = '/places/nearby';
  static const placeSubmissions = '/places/submissions';
  static const mySubmissions = '/places/submissions/mine';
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
  static String tripReadiness(String id) => '/trips/$id/readiness';

  // shared expenses ("hisaab") and settle-up
  static String tripExpenses(String id) => '/trips/$id/expenses';
  static String tripExpense(String id, String expenseId) => '/trips/$id/expenses/$expenseId';
  static String tripExpenseSummary(String id) => '/trips/$id/expenses/summary';
  static String tripSettlements(String id) => '/trips/$id/settlements';

  // social & safety (family share, group trips, album, notifications)
  static String tripShares(String tripId) => '/trips/$tripId/shares';
  static String tripShareRevoke(String tripId, String shareId) => '/trips/$tripId/shares/$shareId';
  static String shareView(String code) => '/trips/shares/$code';
  static String sharePing(String code) => '/trips/shares/$code/ping';
  static String tripInvite(String tripId) => '/trips/$tripId/invite';
  static String tripJoin(String code) => '/trips/join/$code';
  static String tripMembers(String tripId) => '/trips/$tripId/members';
  static String tripPhotos(String tripId) => '/trips/$tripId/photos';
  static String tripPhoto(String tripId, String photoId) => '/trips/$tripId/photos/$photoId';
  static const notifications = '/notifications';
  static String notificationRead(String id) => '/notifications/$id/read';
  static const notificationsReadAll = '/notifications/read-all';

  // guides, experiences & bookings
  static const guides = '/guides';
  static String guide(String id) => '/guides/$id';
  static const experiences = '/experiences';
  static String experience(String id) => '/experiences/$id';
  static const bookings = '/bookings';
  static String bookingCancel(String id) => '/bookings/$id/cancel';

  // hazards & weather
  static const hazardsActive = '/hazards/active';
  static const hazardsClassify = '/hazards/classify-text';
  static const hazardsReplay = '/hazards/replay-benchmark';
  static const weatherDaily = '/weather/daily';
}
