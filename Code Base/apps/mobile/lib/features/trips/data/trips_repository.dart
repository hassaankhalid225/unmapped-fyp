import 'package:flutter_riverpod/flutter_riverpod.dart';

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

  /// Ids of sample trips that older app versions pre-filled for every user.
  static const _legacySampleTripIds = {'demo-swat', 'demo-murree'};

  /// Trip id → its versions, oldest first. A new user starts with no trips.
  late final Map<String, List<Json>> _trips = () {
    final trips = <String, List<Json>>{...?_cache.dummyTrips};
    final hadSamples = trips.keys.any(_legacySampleTripIds.contains);
    trips.removeWhere((id, _) => _legacySampleTripIds.contains(id));
    if (hadSamples) {
      _cache.saveDummyTrips(trips);
      _legacySampleTripIds.forEach(_cache.deleteTrip);
    }
    return trips;
  }();

  void _save() => _cache.saveDummyTrips(_trips);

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
    throw StateError('Trip $id not found');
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
