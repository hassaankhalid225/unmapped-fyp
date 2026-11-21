import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../../core/constants/api_endpoints.dart';
import '../../../core/constants/storage_keys.dart';
import '../../../core/network/api_client.dart';
import '../../../core/network/offline_first.dart';
import '../../../core/storage/local_cache.dart';
import '../../../shared/models/json.dart';
import '../../../shared/models/region.dart';
import 'experience_models.dart';

export 'experience_models.dart';

final experiencesRepositoryProvider = Provider<ExperiencesRepository>(
  (ref) => ExperiencesRepository(ref.watch(apiClientProvider), ref.watch(localCacheProvider)),
);

/// Curated tour packages (GET /experiences). The wishlist for experiences has no API yet,
/// so it is kept on this phone (cleared on logout).
class ExperiencesRepository {
  ExperiencesRepository(this._api, this._cache);
  final ApiClient _api;
  final LocalCache _cache;

  OfflineFirst get _offline => OfflineFirst(_cache);

  Future<List<ExperienceItem>> list(List<Region> regions) => _offline.fetch(
        key: StorageKeys.cacheExperiences,
        remote: () => _api.get<List<dynamic>>(ApiEndpoints.experiences),
        parse: (j) => ((j as List<dynamic>?) ?? const []).cast<Json>().map((e) => _parse(e, regions)).toList(),
      );

  Future<ExperienceItem> get(String id, List<Region> regions) => _offline.fetch(
        key: StorageKeys.cacheExperience(id),
        remote: () => _api.get<Json>(ApiEndpoints.experience(id)),
        parse: (j) => _parse(j! as Json, regions),
      );

  static ExperienceItem _parse(Json j, List<Region> regions) =>
      ExperienceItem.fromJson(j, region: regions.where((r) => r.id == j['region_id']).firstOrNull);

  Set<String> get savedIds => _cache.savedExperiences;
  Future<void> saveIds(Set<String> ids) => _cache.saveSavedExperiences(ids);
}
