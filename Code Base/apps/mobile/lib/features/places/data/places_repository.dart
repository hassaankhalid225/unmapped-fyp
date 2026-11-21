import 'dart:math';

import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../../core/constants/api_endpoints.dart';
import '../../../core/constants/storage_keys.dart';
import '../../../core/network/api_client.dart';
import '../../../core/network/api_exception.dart';
import '../../../core/network/offline_first.dart';
import '../../../core/storage/local_cache.dart';
import '../../../core/utils/logger.dart';
import '../../../shared/models/json.dart';
import '../../../shared/models/place.dart';
import '../../../shared/models/region.dart';
import 'place_models.dart';

export 'place_models.dart';

final placesRepositoryProvider = Provider<PlacesRepository>(
  (ref) => PlacesRepository(ref.watch(apiClientProvider), ref.watch(localCacheProvider)),
);

/// Regions, places, the wishlist, the passport, reviews, check-ins and spot submissions.
///
/// Reads are network-first with the last good response cached in Hive. Check-ins and reviews
/// made without signal go to the sync queue (with an idempotency key) and are sent by [flushQueue].
class PlacesRepository {
  PlacesRepository(this._api, this._cache);
  final ApiClient _api;
  final LocalCache _cache;

  OfflineFirst get _offline => OfflineFirst(_cache);

  static const jobCheckIn = 'checkin';
  static const jobReview = 'review';
  static final _random = Random();

  static List<Json> _items(Object? json) => switch (json) {
        final List<dynamic> l => l.cast<Json>(),
        final Map<String, dynamic> m => ((m['items'] as List<dynamic>?) ?? const []).cast<Json>(),
        _ => const [],
      };

  static String newIdempotencyKey() =>
      '${DateTime.now().microsecondsSinceEpoch.toRadixString(36)}-${_random.nextInt(1 << 32).toRadixString(36)}';

  // ---------------------------------------------------------------- regions
  Future<List<Region>> regions() => _offline.fetch(
        key: StorageKeys.cacheRegions,
        remote: () => _api.get<List<dynamic>>(ApiEndpoints.regions),
        parse: (j) => _items(j).map(Region.fromJson).toList(),
      );

  // ----------------------------------------------------------------- places
  Future<List<PlaceSummary>> search({String? q, String? regionId, bool? hidden, required int limit}) {
    final term = q?.trim();
    final query = <String, dynamic>{
      'limit': limit,
      if (term != null && term.isNotEmpty) 'q': term,
      if (regionId != null) 'region_id': regionId,
      if (hidden != null) 'hidden': hidden,
    };
    return _offline.fetch(
      key: StorageKeys.cachePlaceSearch('${term ?? ''}|${regionId ?? ''}|${hidden ?? ''}|$limit'),
      remote: () => _api.get<Json>(ApiEndpoints.places, query: query),
      parse: (j) => _items(j).map(PlaceSummary.fromJson).toList(),
    );
  }

  Future<PlaceDetail> detail(String id) => _offline.fetch(
        key: StorageKeys.cachePlace(id),
        remote: () => _api.get<Json>(ApiEndpoints.place(id)),
        parse: (j) => PlaceDetail.fromJson(j! as Json),
      );

  Future<List<PlaceSummary>> nearby(double lat, double lng, {int radiusM = 5000}) async {
    final res = await _api.get<List<dynamic>>(ApiEndpoints.placesNearby, query: {'lat': lat, 'lng': lng, 'radius_m': radiusM});
    return _items(res).map(PlaceSummary.fromJson).toList();
  }

  // --------------------------------------------------------------- wishlist
  Future<List<PlaceSummary>> savedPlaces() => _offline.fetch(
        key: StorageKeys.cacheSavedPlaces,
        remote: () => _api.get<List<dynamic>>(ApiEndpoints.savedPlaces),
        parse: (j) => _items(j).map(PlaceSummary.fromJson).toList(),
      );

  Future<void> savePlace(String id) => _api.post<dynamic>(ApiEndpoints.savedPlace(id));
  Future<void> unsavePlace(String id) => _api.delete(ApiEndpoints.savedPlace(id));

  // --------------------------------------------------------------- passport
  Future<Passport> passport() => _offline.fetch(
        key: StorageKeys.cachePassport,
        remote: () => _api.get<Json>(ApiEndpoints.myCheckins),
        parse: (j) => Passport.fromJson(j! as Json),
      );

  // ---------------------------------------------------------------- reviews
  /// Server reviews plus this traveller's queued (offline) ones for the place.
  /// If the backend does not expose the list yet (404/405) only the queued ones are returned.
  Future<List<PlaceReview>> reviews(String placeId) async {
    final queued = [
      for (final MapEntry(:key, :value) in _cache.pendingJobs.entries)
        if (value['type'] == jobReview && value['place_id'] == placeId)
          PlaceReview(
            id: key,
            placeId: placeId,
            rating: (value['body'] as Json).integer('rating'),
            body: (value['body'] as Json).strOrNull('body'),
            createdAt: DateTime.tryParse(value['at'] as String? ?? ''),
            pending: true,
          ),
    ];
    try {
      final server = await _offline.fetch(
        key: StorageKeys.cachePlaceReviews(placeId),
        remote: () => _api.get<Object?>(ApiEndpoints.placeReviews(placeId)),
        parse: (j) => _items(j).map(PlaceReview.fromJson).toList(),
      );
      return [...queued, ...server];
    } on ApiException catch (e) {
      if (e.isNotFound || e.canUseCache) return queued;
      rethrow;
    }
  }

  Future<WriteResult> review(String placeId, {required int rating, String? body}) => _sendOrQueue(
        type: jobReview,
        placeId: placeId,
        body: {'rating': rating, if (body != null && body.isNotEmpty) 'body': body},
      );

  // --------------------------------------------------------------- check-in
  /// The server checks the distance; an error explains when the traveller is too far away.
  Future<WriteResult> checkIn(String placeId, {required double lat, required double lng}) =>
      _sendOrQueue(type: jobCheckIn, placeId: placeId, body: {'lat': lat, 'lng': lng});

  // ------------------------------------------------------------ submissions
  Future<SpotSubmission> submitSpot({
    required String regionId,
    required String name,
    required double lat,
    required double lng,
    String? description,
  }) async {
    final res = await _api.post<Json>(ApiEndpoints.placeSubmissions, body: {
      'region_id': regionId,
      'name': name,
      'lat': lat,
      'lng': lng,
      if (description != null && description.isNotEmpty) 'description': description,
    });
    return SpotSubmission.fromJson(res);
  }

  Future<List<SpotSubmission>> mySubmissions() => _offline.fetch(
        key: StorageKeys.cacheSubmissions,
        remote: () => _api.get<List<dynamic>>(ApiEndpoints.mySubmissions),
        parse: (j) => _items(j).map(SpotSubmission.fromJson).toList(),
      );

  // ------------------------------------------------------------- sync queue
  Future<void> _send(String type, String placeId, Json body, String key) => switch (type) {
        jobCheckIn => _api.post<dynamic>(ApiEndpoints.placeCheckins(placeId), body: body, headers: {'Idempotency-Key': key}),
        _ => _api.post<dynamic>(ApiEndpoints.placeReviews(placeId), body: body, headers: {'Idempotency-Key': key}),
      };

  Future<WriteResult> _sendOrQueue({required String type, required String placeId, required Json body}) async {
    final key = newIdempotencyKey();
    try {
      await _send(type, placeId, body, key);
      return WriteResult.sent;
    } on ApiException catch (e) {
      if (!e.isOffline) rethrow;
      await _cache.enqueue(key, {
        'type': type,
        'place_id': placeId,
        'body': body,
        'at': DateTime.now().toIso8601String(),
      });
      return WriteResult.queued;
    }
  }

  int get pendingCount => _cache.pendingJobs.length;

  /// Sends queued check-ins and reviews in order. Stops at the first network failure (still offline);
  /// drops jobs the server rejects for good (e.g. too far away, already reviewed). Returns how many were sent.
  Future<int> flushQueue() async {
    var sent = 0;
    final jobs = _cache.pendingJobs.entries.toList()
      ..sort((a, b) => (a.value['at'] as String? ?? '').compareTo(b.value['at'] as String? ?? ''));
    for (final MapEntry(:key, :value) in jobs) {
      try {
        await _send(value['type'] as String, value['place_id'] as String, value['body'] as Json, key);
        sent++;
        await _cache.dequeue(key);
      } on ApiException catch (e) {
        if (e.canUseCache || e.isUnauthorized) break;
        AppLogger.d('sync: dropped ${value['type']} for ${value['place_id']}: ${e.message}');
        await _cache.dequeue(key);
      }
    }
    return sent;
  }
}
