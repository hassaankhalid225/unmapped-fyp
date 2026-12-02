abstract final class StorageKeys {
  // secure storage
  static const accessToken = 'access_token';
  static const refreshToken = 'refresh_token';

  // hive boxes
  static const settingsBox = 'settings';
  static const offlineTripsBox = 'offline_trips';
  static const syncQueueBox = 'sync_queue';

  /// Last good API responses (stale-while-offline). Cleared on logout.
  static const apiCacheBox = 'api_cache';

  // settings keys
  static const onboardingDone = 'onboarding_done';
  static const themeMode = 'theme_mode';
  static const recentSearches = 'recent_searches';
  static const deviceSettings = 'device_settings';
  static const savedExperiences = 'saved_experiences';
  static const routePrefix = 'route:';

  /// Bumped when the on-device data layout changes; see LocalCache.migrate().
  static const schemaVersion = 'schema_version';

  /// Keys written by the old local-only (pre-API) builds. Removed on first launch.
  static const legacyKeys = ['dummy_user', 'dummy_trips', 'user_data'];
  static const legacyUserData = 'user_data';

  // api cache keys
  static const cacheMe = 'me';
  static const cacheRegions = 'regions';
  static const cacheTrips = 'trips';
  static const cacheSavedPlaces = 'saved_places';
  static const cachePassport = 'passport';
  static const cacheSubmissions = 'submissions';
  static const cacheExperiences = 'experiences';
  static const cacheGuides = 'guides';
  static const cacheBookings = 'bookings';
  static const cacheNotifications = 'notifications';
  static String cachePlace(String id) => 'place:$id';
  static String cachePlaceSearch(String key) => 'places:$key';
  static String cachePlaceReviews(String id) => 'reviews:$id';
  static String cacheTrip(String id) => 'trip:$id';
  static String cacheExperience(String id) => 'experience:$id';
  static String cacheGuide(String id) => 'guide:$id';
  static String cacheTripPhotos(String id) => 'photos:$id';
  static String cacheTripMembers(String id) => 'members:$id';
  static String cacheTripShares(String id) => 'shares:$id';
  static String cacheAlerts(String key) => 'alerts:$key';
  static const cacheAchievements = 'achievements';
  static String cacheReadiness(String id) => 'readiness:$id';
  static String cacheExpenses(String id) => 'expenses:$id';
  static String cacheExpenseSummary(String id) => 'expense_summary:$id';

  /// Ticked packing-list items per trip (device only, in the settings box).
  static String packingChecked(String tripId) => 'packing:$tripId';
}

/// Device-only toggles. Stored as one JSON map under StorageKeys.deviceSettings.
abstract final class DeviceSettingsKeys {
  static const notifyAlerts = 'notify_alerts';
  static const notifyTrips = 'notify_trips';
  static const wifiPhotos = 'wifi_photos';
  static const langUr = 'lang_ur';
  static const all = [notifyAlerts, notifyTrips, wifiPhotos, langUr];
}
