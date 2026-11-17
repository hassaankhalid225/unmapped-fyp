import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../../core/constants/app_constants.dart';
import '../../../core/constants/app_enums.dart';
import '../../../core/constants/dummy_constants.dart';
import '../../../core/dummy/dummy_data.dart';
import '../../../core/storage/local_cache.dart';
import '../../../shared/models/json.dart';
import 'dummy_trip_builder.dart';
import 'trip_models.dart';

final tripsRepositoryProvider = Provider<TripsRepository>(
  (ref) => TripsRepository(ref.watch(dummyDataProvider), ref.watch(localCacheProvider)),
);

/// Trips from local dummy data. Every call is immediate, so screens need no loader.
class TripsRepository {
  TripsRepository(this._data, this._cache) : _builder = DummyTripBuilder(_data);
  final DummyData _data;
  final LocalCache _cache;
  final DummyTripBuilder _builder;

  /// Trip id → its versions, oldest first.
  late final Map<String, List<Json>> _trips = () {
    final cached = _cache.dummyTrips;
    if (cached != null && cached.isNotEmpty) return cached;
    return _seed();
  }();

  void _save() => _cache.saveDummyTrips(_trips);

  Map<String, List<Json>> _seed() {
    final now = DateTime.now();
    TripRequest request(String regionSlug, int days, Pace pace, Duration startsIn) => TripRequest(
          regionSlug: regionSlug,
          startLat: AppConstants.pakistanCenterLat,
          startLng: AppConstants.pakistanCenterLng,
          startLabel: AppConstants.defaultStartLabel,
          startDate: now.add(startsIn),
          days: days,
          pace: pace,
          interests: const {PlaceCategory.viewpoint, PlaceCategory.lake, PlaceCategory.waterfall, PlaceCategory.trail},
          budget: BudgetBand.mid,
          vehicle: VehicleType.car,
        );
    final swat = _data.regions.first.str('slug');
    final murree = _data.regions.last.str('slug');
    final seeded = <String, List<Json>>{
      DummyConstants.seedSwatTripId: [
        _builder.create(
          request(swat, DummyConstants.seedSwatDays, Pace.normal, DummyConstants.seedSwatStartsIn),
          id: DummyConstants.seedSwatTripId,
          now: now,
        ),
      ],
      DummyConstants.seedMurreeTripId: [
        _builder.create(
          request(murree, DummyConstants.seedMurreeDays, Pace.relaxed, DummyConstants.seedMurreeStartsIn),
          id: DummyConstants.seedMurreeTripId,
          now: now,
        ),
      ],
    };
    _cache.saveDummyTrips(seeded);
    return seeded;
  }

  List<Region> regions() => _data.regions.map(Region.fromJson).toList();

  Trip create(TripRequest req) {
    final now = DateTime.now();
    final id = 'trip-${now.microsecondsSinceEpoch}';
    final trip = _builder.create(req, id: id, now: now);
    _trips[id] = [trip];
    _save();
    return Trip.fromJson(trip);
  }

  Trip get(String id) {
    final versions = _trips[id];
    if (versions != null && versions.isNotEmpty) {
      return Trip.fromJson(versions.last);
    }
    if (_trips.isNotEmpty) {
      return Trip.fromJson(_trips.values.first.last);
    }
    return Trip.fromJson(_seed().values.first.last);
  }

  List<TripListItem> list() => _trips.values.map((v) => TripListItem.fromJson(v.last)).toList().reversed.toList();

  Trip _add(String id, Json version) {
    _trips[id]!.add(version);
    _save();
    return Trip.fromJson(version);
  }

  Trip reroute(String id, RerouteRequest req) => _add(id, _builder.reroute(_trips[id]!.last, req, DateTime.now()));

  List<TripVersion> versions(String id) => _trips[id]!.reversed
      .map((v) => TripVersion.fromJson(<String, dynamic>{...v, 'version_no': v.integer('version')}))
      .toList();

  /// Restoring adds a new latest version, so nothing is lost.
  Trip restore(String id, int version) {
    final all = _trips[id]!;
    final chosen = all.firstWhere((v) => v.integer('version') == version);
    return _add(id, <String, dynamic>{
      ...chosen,
      'version': all.last.integer('version') + 1,
      'created_at': DateTime.now().toIso8601String(),
    });
  }

  Trip rename(String id, String title) {
    _trips[id] = [for (final v in _trips[id]!) <String, dynamic>{...v, 'title': title}];
    _save();
    return get(id);
  }

  void delete(String id) {
    _trips.remove(id);
    _save();
    _cache.deleteTrip(id);
  }

  void downloadOffline(String id) => _cache.saveTrip(id, _trips[id]!.last);

  bool isOffline(String id) => _cache.hasTrip(id);
}
