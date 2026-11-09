import 'app_enums.dart';

/// Settings for the local dummy data, used while the app is not attached to the API.
abstract final class DummyConstants {
  static const dataAsset = 'assets/dummy/app_data.json';

  /// Stand-in stops for destinations with no real places yet:
  /// (suffix, category, lat offset, lng offset, visit minutes, hidden).
  static const stopTemplates = <(String, String, double, double, int, bool)>[
    ('Viewpoint', 'viewpoint', 0.018, 0.012, 45, false),
    ('Main Bazaar', 'market', -0.006, 0.004, 60, false),
    ('Heritage Walk', 'heritage', 0.004, -0.014, 60, false),
    ('Family Park', 'park', -0.014, -0.010, 45, false),
    ('Food Street', 'food', 0.002, 0.009, 60, false),
    ('Riverside', 'meadow', 0.030, -0.022, 75, false),
    ('Forest Trail', 'trail', 0.042, 0.028, 90, false),
    ('Hidden Ridge', 'viewpoint', -0.036, 0.034, 60, true),
    ('Quiet Waterfall', 'waterfall', 0.055, -0.040, 75, true),
  ];
  static const stopPopularity = 0.5;
  static const stopCredibility = 0.6;
  static const stopSafety = 'B';
  static const stopAccess = 2;
  static const stopDescription = 'Sample stop until real places are added for this destination.';
  static const userRole = 'traveller';

  static const seedSwatTripId = 'demo-swat';
  static const seedMurreeTripId = 'demo-murree';
  static const seedSwatDays = 3;
  static const seedMurreeDays = 2;
  static const seedSwatStartsIn = Duration(days: 7);
  static const seedMurreeStartsIn = Duration(days: 21);

  static const stopsPerDay = {Pace.relaxed: 2, Pace.normal: 3, Pace.packed: 4};

  static const firstDayStartHour = 7;
  static const otherDayStartHour = 9;
  static const dayEndHour = 19;

  static const roadFactor = 1.3;
  static const averageSpeedKmh = 40.0;

  static const fuelPkrPerKm = {
    VehicleType.car: 25,
    VehicleType.suv4x4: 40,
    VehicleType.motorbike: 9,
    VehicleType.public: 12,
  };
  static const foodPkrPerPersonDay = {BudgetBand.low: 1200, BudgetBand.mid: 2500, BudgetBand.high: 5000};
  static const stayPkrPerNight = {BudgetBand.low: 3000, BudgetBand.mid: 8000, BudgetBand.high: 18000};
}
