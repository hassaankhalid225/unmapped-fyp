import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../../core/constants/api_endpoints.dart';
import '../../../core/constants/storage_keys.dart';
import '../../../core/network/api_client.dart';
import '../../../core/network/offline_first.dart';
import '../../../core/storage/local_cache.dart';
import '../../../shared/models/json.dart';
import '../../auth/presentation/providers/auth_controller.dart';

final achievementsRepositoryProvider = Provider<AchievementsRepository>(
  (ref) => AchievementsRepository(ref.watch(apiClientProvider), ref.watch(localCacheProvider)),
);

/// Badges and explorer level (GET /users/me/achievements). Resets when the account changes.
final achievementsProvider = FutureProvider.autoDispose<Achievements>((ref) {
  if (ref.watch(currentUserIdProvider) == null) return Future.value(Achievements.empty);
  return ref.watch(achievementsRepositoryProvider).mine();
});

class Badge {
  const Badge({
    required this.key,
    required this.title,
    required this.description,
    required this.icon,
    required this.group,
    required this.progress,
    required this.target,
    required this.earned,
  });

  final String key, title, description, icon, group;
  final int progress, target;
  final bool earned;

  double get fraction => target == 0 ? 0 : (progress / target).clamp(0, 1).toDouble();

  factory Badge.fromJson(Json j) => Badge(
        key: j.str('key'),
        title: j.str('title'),
        description: j.str('description'),
        icon: j.str('icon'),
        group: j.str('group'),
        progress: j.integer('progress'),
        target: j.integer('target', 1),
        earned: j.boolean('earned'),
      );
}

class Achievements {
  const Achievements({
    required this.level,
    required this.earned,
    required this.total,
    required this.badges,
    this.nextLevel,
    this.badgesToNextLevel = 0,
  });

  static const empty = Achievements(level: '', earned: 0, total: 0, badges: []);

  final String level;
  final String? nextLevel;
  final int badgesToNextLevel, earned, total;
  final List<Badge> badges;

  /// Badges grouped in API order (explore, hidden, community, planning).
  Map<String, List<Badge>> get byGroup {
    final out = <String, List<Badge>>{};
    for (final b in badges) {
      (out[b.group] ??= []).add(b);
    }
    return out;
  }

  factory Achievements.fromJson(Json j) => Achievements(
        level: j.str('level'),
        nextLevel: j.strOrNull('next_level'),
        badgesToNextLevel: j.integer('badges_to_next_level'),
        earned: j.integer('earned'),
        total: j.integer('total'),
        badges: j.list('badges', Badge.fromJson),
      );
}

class AchievementsRepository {
  AchievementsRepository(this._api, this._cache);
  final ApiClient _api;
  final LocalCache _cache;

  Future<Achievements> mine() => OfflineFirst(_cache).fetch(
        key: StorageKeys.cacheAchievements,
        remote: () => _api.get<Json>(ApiEndpoints.myAchievements),
        parse: (j) => Achievements.fromJson(j! as Json),
      );
}
