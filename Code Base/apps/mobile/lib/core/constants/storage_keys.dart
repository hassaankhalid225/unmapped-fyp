abstract final class StorageKeys {
  // secure storage
  static const accessToken = 'access_token';
  static const refreshToken = 'refresh_token';

  // hive boxes
  static const settingsBox = 'settings';
  static const offlineTripsBox = 'offline_trips';
  static const syncQueueBox = 'sync_queue';

  // settings keys
  static const onboardingDone = 'onboarding_done';
  static const themeMode = 'theme_mode';
  static const recentSearches = 'recent_searches';
  static const userData = 'user_data';
  static const routePrefix = 'route:';
  static const dummyUser = 'dummy_user';
  static const dummyTrips = 'dummy_trips';
}
