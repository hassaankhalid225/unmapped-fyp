import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../../core/constants/api_endpoints.dart';
import '../../../core/constants/app_constants.dart';
import '../../../core/constants/storage_keys.dart';
import '../../../core/network/api_client.dart';
import '../../../core/network/api_exception.dart';
import '../../../core/network/offline_first.dart';
import '../../../core/storage/local_cache.dart';
import '../../../shared/models/json.dart';
import 'trip_models.dart';

final tripsRepositoryProvider = Provider<TripsRepository>(
  (ref) => TripsRepository(ref.watch(apiClientProvider), ref.watch(localCacheProvider)),
);

/// Trips live on the server; the server planner builds every itinerary (AGENTS.md §2.1).
///
/// A trip downloaded with [downloadOffline] is stored as its full offline bundle in Hive and
/// opens with no network (AGENTS.md §2.4). Other reads fall back to the last cached response.
class TripsRepository {
  TripsRepository(this._api, this._cache);
  final ApiClient _api;
  final LocalCache _cache;

  OfflineFirst get _offline => OfflineFirst(_cache);

  /// POST /trips. The server plans the itinerary; this can take a while.
  Future<Trip> create(TripRequest req, {String? title}) async {
    final json = await _api.post<Json>(
      ApiEndpoints.trips,
      body: {...req.toJson(), if (title != null) 'title': title},
      timeout: AppConstants.planTimeout,
    );
    await _cache.writeJson(StorageKeys.cacheTrip(json.str('id')), json);
    return Trip.fromJson(json);
  }

  /// GET /trips (first page, newest first). Offline: the cached list, else the downloaded trips.
  Future<List<TripListItem>> list() async {
    try {
      return await _offline.fetch(
        key: StorageKeys.cacheTrips,
        remote: () => _api.get<Json>(ApiEndpoints.trips, query: {'limit': AppConstants.tripListLimit}),
        parse: (j) => (j! as Json).list('items', TripListItem.fromJson),
      );
    } on ApiException catch (e) {
      if (!e.canUseCache) rethrow;
      final offline = offlineTrips();
      if (offline.isEmpty) rethrow;
      return offline.map(TripListItem.fromTrip).toList();
    }
  }

  /// GET /trips/{id}. Offline: the downloaded bundle first, then the last cached copy.
  Future<Trip> get(String id) async {
    try {
      final json = await _api.get<Json>(ApiEndpoints.trip(id));
      await _cache.writeJson(StorageKeys.cacheTrip(id), json);
      return Trip.fromJson(json);
    } on ApiException catch (e) {
      if (!e.canUseCache) rethrow;
      final local = offlineTrip(id) ?? _offline.cached(StorageKeys.cacheTrip(id), (j) => Trip.fromJson(j! as Json));
      if (local == null) rethrow;
      return local;
    }
  }

  Future<Trip> _write(String id, Future<Json> call) async {
    final json = await call;
    await _cache.writeJson(StorageKeys.cacheTrip(id), json);
    if (isOffline(id)) await _refreshBundleTrip(id, json);
    return Trip.fromJson(json);
  }

  /// Keeps a downloaded copy in step with edits made online.
  Future<void> _refreshBundleTrip(String id, Json trip) async {
    final bundle = _cache.readTrip(id);
    if (bundle != null) await _cache.saveTrip(id, {...bundle, 'trip': trip});
  }

  Future<Trip> rename(String id, String title) =>
      _write(id, _api.patch<Json>(ApiEndpoints.trip(id), body: {'title': title}));

  Future<Trip> reroute(String id, RerouteRequest req) =>
      _write(id, _api.post<Json>(ApiEndpoints.tripReroute(id), body: req.toJson(), timeout: AppConstants.planTimeout));

  Future<List<TripVersion>> versions(String id) async {
    final res = await _api.get<List<dynamic>>(ApiEndpoints.tripVersions(id));
    return res.cast<Json>().map(TripVersion.fromJson).toList()..sort((a, b) => b.number.compareTo(a.number));
  }

  /// Restoring creates a new latest version on the server, so nothing is lost.
  Future<Trip> restore(String id, int version) =>
      _write(id, _api.post<Json>(ApiEndpoints.tripRestore(id, version)));

  Future<void> delete(String id) async {
    await _api.delete(ApiEndpoints.trip(id));
    await _cache.deleteTrip(id);
    await _cache.removeJson(StorageKeys.cacheTrip(id));
  }

  /// Downloads the offline bundle (itinerary, places, alerts, emergency numbers) into Hive.
  Future<OfflineBundle> downloadOffline(String id) async {
    final json = await _api.get<Json>(ApiEndpoints.tripOffline(id));
    final bundle = OfflineBundle.fromJson(json);
    await _cache.saveTrip(id, json);
    return bundle;
  }

  Future<void> removeOffline(String id) => _cache.deleteTrip(id);

  bool isOffline(String id) => _cache.hasTrip(id);

  OfflineBundle? offlineBundle(String id) {
    final json = _cache.readTrip(id);
    return json == null ? null : OfflineBundle.fromJson(json);
  }

  Trip? offlineTrip(String id) => offlineBundle(id)?.trip;

  /// Every downloaded trip, newest start date first. Works with no network.
  List<Trip> offlineTrips() => [
        for (final id in _cache.offlineTripIds)
          if (offlineTrip(id) case final Trip t) t,
      ]..sort((a, b) => b.startDate.compareTo(a.startDate));
}
