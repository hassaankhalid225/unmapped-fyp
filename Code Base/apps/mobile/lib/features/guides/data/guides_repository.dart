import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../../core/constants/api_endpoints.dart';
import '../../../core/constants/storage_keys.dart';
import '../../../core/network/api_client.dart';
import '../../../core/network/offline_first.dart';
import '../../../core/storage/local_cache.dart';
import '../../../shared/models/json.dart';

final guidesRepositoryProvider = Provider<GuidesRepository>(
  (ref) => GuidesRepository(ref.watch(apiClientProvider), ref.watch(localCacheProvider)),
);

/// GuideOut: a verified local guide who can be booked by the day.
class Guide {
  const Guide({
    required this.id,
    required this.regionId,
    required this.name,
    required this.languages,
    required this.specialties,
    required this.dailyRatePkr,
    required this.rating,
    required this.tripsCompleted,
    required this.isVerified,
    this.bio,
    this.phone,
    this.avatarUrl,
  });

  final String id, regionId, name;
  final List<String> languages, specialties;
  final int dailyRatePkr;
  final double rating;
  final int tripsCompleted;
  final bool isVerified;
  final String? bio, phone, avatarUrl;

  String get speciality => specialties.isEmpty ? '' : specialties.first;
  String get initials => name.split(' ').where((w) => w.isNotEmpty).take(2).map((w) => w[0]).join();

  factory Guide.fromJson(Json j) => Guide(
        id: j.str('id'),
        regionId: j.str('region_id'),
        name: j.str('full_name'),
        languages: j.strings('languages'),
        specialties: j.strings('specialties'),
        dailyRatePkr: j.integer('daily_rate_pkr'),
        rating: j.dbl('rating'),
        tripsCompleted: j.integer('trips_completed'),
        isVerified: j.boolean('is_verified'),
        bio: j.strOrNull('bio'),
        phone: j.strOrNull('phone'),
        avatarUrl: j.strOrNull('avatar_url'),
      );
}

/// GET /guides and /guides/{id}, cached for offline reading.
class GuidesRepository {
  GuidesRepository(this._api, this._cache);
  final ApiClient _api;
  final LocalCache _cache;

  OfflineFirst get _offline => OfflineFirst(_cache);

  Future<List<Guide>> list() => _offline.fetch(
        key: StorageKeys.cacheGuides,
        remote: () => _api.get<List<dynamic>>(ApiEndpoints.guides),
        parse: (j) => ((j as List<dynamic>?) ?? const []).cast<Json>().map(Guide.fromJson).toList(),
      );

  Future<Guide> get(String id) => _offline.fetch(
        key: StorageKeys.cacheGuide(id),
        remote: () => _api.get<Json>(ApiEndpoints.guide(id)),
        parse: (j) => Guide.fromJson(j! as Json),
      );
}
