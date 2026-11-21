import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../../core/constants/api_endpoints.dart';
import '../../../core/constants/storage_keys.dart';
import '../../../core/network/api_client.dart';
import '../../../core/network/offline_first.dart';
import '../../../core/storage/local_cache.dart';
import '../../../shared/models/json.dart';

final notificationsRepositoryProvider = Provider<NotificationsRepository>(
  (ref) => NotificationsRepository(ref.watch(apiClientProvider), ref.watch(localCacheProvider)),
);

/// NotificationOut. [type] is hazard, booking, verification, trip or system.
class AppNotification {
  const AppNotification({
    required this.id,
    required this.type,
    required this.title,
    required this.body,
    required this.isRead,
    required this.createdAt,
  });

  final String id, type, title, body;
  final bool isRead;
  final DateTime createdAt;

  AppNotification read() =>
      AppNotification(id: id, type: type, title: title, body: body, isRead: true, createdAt: createdAt);

  factory AppNotification.fromJson(Json j) => AppNotification(
        id: j.str('id'),
        type: j.str('type'),
        title: j.str('title'),
        body: j.strOrNull('body') ?? '',
        isRead: j.boolean('is_read'),
        createdAt: j.date('created_at').toLocal(),
      );
}

class NotificationsRepository {
  NotificationsRepository(this._api, this._cache);
  final ApiClient _api;
  final LocalCache _cache;

  Future<List<AppNotification>> list() => OfflineFirst(_cache).fetch(
        key: StorageKeys.cacheNotifications,
        remote: () => _api.get<List<dynamic>>(ApiEndpoints.notifications),
        parse: (j) => ((j as List<dynamic>?) ?? const []).cast<Json>().map(AppNotification.fromJson).toList(),
      );

  Future<void> markRead(String id) => _api.post<dynamic>(ApiEndpoints.notificationRead(id));
  Future<void> markAllRead() => _api.post<dynamic>(ApiEndpoints.notificationsReadAll);
}
