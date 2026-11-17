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

  /// Guests get a generated account on this domain so trips can be saved.
  static const guestEmailDomain = 'guest.unmapped.pk';
  static const guestSecretLength = 32;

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

  // Weather
  static const weatherUrl = 'https://api.open-meteo.com/v1/forecast';
  static const weatherForecastDays = 16;

  // Family share
  static const shareHourOptions = [2, 8, 24, 72];

  // Search & lists
  static const recentSearchLimit = 5;
  static const hiddenPreviewLimit = 4;
  static const searchLimit = 30;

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
  static const connectTimeout = Duration(seconds: 10);
  static const receiveTimeout = Duration(seconds: 30);

  /// Emergency numbers available offline (mirror backend core/constants.py).
  static const emergencyContacts = <(String, String)>[
    ('Rescue 1122', '1122'),
    ('Police', '15'),
    ('Motorway Police', '130'),
    ('Edhi Ambulance', '115'),
  ];
}
