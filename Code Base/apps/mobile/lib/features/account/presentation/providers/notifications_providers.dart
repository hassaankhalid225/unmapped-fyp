import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../../auth/presentation/providers/auth_controller.dart';
import '../../data/notifications_repository.dart';

final notificationsProvider =
    AsyncNotifierProvider.autoDispose<NotificationsController, List<AppNotification>>(NotificationsController.new);

/// Inbox with optimistic "mark read".
class NotificationsController extends AutoDisposeAsyncNotifier<List<AppNotification>> {
  NotificationsRepository get _repo => ref.read(notificationsRepositoryProvider);

  @override
  Future<List<AppNotification>> build() {
    ref.watch(currentUserIdProvider);
    return _repo.list();
  }

  Future<void> markRead(String id) async {
    final all = state.valueOrNull ?? const <AppNotification>[];
    state = AsyncData([for (final n in all) n.id == id ? n.read() : n]);
    await _repo.markRead(id);
  }

  Future<void> markAllRead() async {
    final all = state.valueOrNull ?? const <AppNotification>[];
    state = AsyncData([for (final n in all) n.read()]);
    await _repo.markAllRead();
  }
}
