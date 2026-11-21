import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../../core/constants/api_endpoints.dart';
import '../../../core/constants/storage_keys.dart';
import '../../../core/network/api_client.dart';
import '../../../core/network/offline_first.dart';
import '../../../core/storage/local_cache.dart';
import '../../../shared/models/json.dart';
import 'trip_models.dart';

final hazardsRepositoryProvider = Provider<HazardsRepository>(
  (ref) => HazardsRepository(ref.watch(apiClientProvider), ref.watch(localCacheProvider)),
);

/// Live road and weather alerts (GET /hazards/active). Cached so the last alerts show offline.
class HazardsRepository {
  HazardsRepository(this._api, this._cache);
  final ApiClient _api;
  final LocalCache _cache;

  /// [bbox] = "minLng,minLat,maxLng,maxLat".
  Future<List<HazardAlert>> active(String bbox) => OfflineFirst(_cache).fetch(
        key: StorageKeys.cacheAlerts(bbox),
        remote: () => _api.get<List<dynamic>>(ApiEndpoints.hazardsActive, query: {'bbox': bbox}),
        parse: (j) => ((j as List<dynamic>?) ?? const []).cast<Json>().map(HazardAlert.fromJson).toList(),
      );
}
