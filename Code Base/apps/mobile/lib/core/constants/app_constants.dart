/// App-wide constants. Change branding and limits ONLY here.
abstract final class AppConstants {
  static const appName = 'Unmapped';
  static const appVersion = '1.0.0';
  static const tagline = "Discover the Pakistan maps don't show.";
  static const supportEmail = 'support@unmapped.pk';
  static const mapUserAgent = 'pk.unmapped.app';
  static const mapAttribution = 'OpenStreetMap contributors';

  /// Photos bundled with the app. All from Wikimedia Commons, CC BY-SA 4.0.
  static const scenePhotoCredits = <(String, String)>[
    ('Kalam, Swat', 'Muhammad Akram Attari'),
    ('Mahodand Lake', 'Bilalzahid12345'),
    ('Jarogo Waterfall', 'Samikhanjb1'),
    ('Murree', 'Usamashahid433'),
    ('Galyat', 'Hamza Bin Asim'),
  ];
  static const photoLicense = 'CC BY-SA 4.0, Wikimedia Commons';

  /// Staff accounts cannot delete themselves from the app.
  static const staffRoles = {'admin', 'moderator'};

  // Google
  static const androidPackage = 'pk.unmapped.unmapped';
  static const iosBundleId = 'pk.unmapped.unmapped';
  static const googleRegionCodes = ['pk'];
  static const googleNearbyLimit = 10;
  static const googleNearbyRadiusMeters = 15000.0;

  /// Google's terms allow keeping route geometry for at most 30 days.
  static const googleRouteCacheLife = Duration(days: 30);

  // Notifications
  static const notificationChannelId = 'trip_updates';
  static const notificationChannelName = 'Trip updates';
  static const notificationIcon = '@mipmap/ic_launcher';

  // Weather (GET /weather/daily accepts at most 14 days)
  static const weatherForecastDays = 14;

  // Family share
  static const shareHourOptions = [2, 8, 24, 72];

  // Search & lists
  static const recentSearchLimit = 5;
  static const hiddenPreviewLimit = 4;
  static const searchLimit = 30;
  static const nearbyRadiusMeters = 5000;
  static const nearbyPreviewLimit = 6;

  // Trip limits (mirror backend Settings)
  static const minTripDays = 1;
  static const maxTripDays = 10;
  static const defaultTripDays = 3;
  static const defaultStabilityRatio = 0.5;
  static const defaultStartLabel = 'Islamabad';
  static const checkinMaxDistanceMeters = 500;

  // Map
  static const defaultMapZoom = 9.0;
  static const minMapZoom = 5.0;
  static const maxMapZoom = 18.0;
  static const pakistanCenterLat = 33.6844;
  static const pakistanCenterLng = 73.0479;

  // Paging & network
  static const pageSize = 20;
  static const tripListLimit = 50;
  static const connectTimeout = Duration(seconds: 10);
  static const receiveTimeout = Duration(seconds: 30);

  /// The planner can take a while (routing + optimisation) — POST /trips and /reroute wait this long.
  static const planTimeout = Duration(seconds: 90);

  /// How often queued offline check-ins/reviews are retried while the app is open.
  static const syncInterval = Duration(minutes: 1);

  /// How often a live family share sends the phone's position.
  static const sharePingInterval = Duration(minutes: 2);

  /// Emergency numbers available offline (mirror backend core/constants.py).
  static const emergencyContacts = <(String, String)>[
    ('Rescue 1122', '1122'),
    ('Police', '15'),
    ('Motorway Police', '130'),
    ('Edhi Ambulance', '115'),
  ];
}
