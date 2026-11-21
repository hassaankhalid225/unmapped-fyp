import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../../../core/constants/app_strings.dart';
import '../../../../core/network/api_exception.dart';
import '../../../../core/theme/app_colors.dart';
import '../../../../core/theme/app_spacing.dart';
import '../../../../core/widgets/controls.dart';
import '../../../../core/widgets/motion.dart';
import '../../../../core/widgets/state_views.dart';
import '../../data/notifications_repository.dart';
import '../providers/notifications_providers.dart';

/// An inbox on a vertical timeline, split into today and earlier.
class NotificationsScreen extends ConsumerWidget {
  const NotificationsScreen({super.key});

  static const _dot = 34.0;
  static const _hoursInDay = 24;

  (IconData, Color) _style(String kind) => switch (kind) {
        'hazard' => (Icons.warning_amber_rounded, AppColors.danger),
        'booking' => (Icons.confirmation_number_rounded, AppColors.info),
        'verification' => (Icons.verified_rounded, AppColors.forestGreen),
        'trip' => (Icons.route_rounded, AppColors.teal),
        _ => (Icons.auto_awesome_rounded, AppColors.marigold),
      };

  static int _hoursAgo(AppNotification n) => DateTime.now().difference(n.createdAt).inHours;

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final text = Theme.of(context).textTheme;
    final async = ref.watch(notificationsProvider);
    final all = async.valueOrNull ?? const <AppNotification>[];
    final notifier = ref.read(notificationsProvider.notifier);
    final today = all.where((n) => _hoursAgo(n) < _hoursInDay).toList();
    final earlier = all.where((n) => _hoursAgo(n) >= _hoursInDay).toList();

    Future<void> act(Future<void> Function() call) async {
      try {
        await call();
      } on ApiException catch (e) {
        if (context.mounted) showSnack(context, e.message);
      }
    }

    Widget item(AppNotification n, int i) {
      final (icon, color) = _style(n.type);
      final unread = !n.isRead;
      return Reveal(
        index: i,
        child: InkWell(
          onTap: unread ? () => act(() => notifier.markRead(n.id)) : null,
          child: IntrinsicHeight(
            child: Row(
              crossAxisAlignment: CrossAxisAlignment.stretch,
              children: [
                SizedBox(
                  width: _dot,
                  child: Stack(
                    alignment: Alignment.topCenter,
                    children: [
                      Container(width: 2, color: AppColors.contour),
                      CircleAvatar(radius: _dot / 2, backgroundColor: color, child: Icon(icon, size: 18, color: AppColors.white)),
                    ],
                  ),
                ),
                AppSpacing.gapSm,
                Expanded(
                  child: Padding(
                    padding: const EdgeInsets.only(bottom: AppSpacing.lg),
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Row(
                          children: [
                            Expanded(child: Text(n.title, style: unread ? text.titleLarge : text.titleMedium)),
                            Text(AppStrings.hoursAgo(_hoursAgo(n)), style: text.bodySmall),
                          ],
                        ),
                        Text(n.body, style: text.bodyMedium?.copyWith(color: AppColors.muted)),
                      ],
                    ),
                  ),
                ),
              ],
            ),
          ),
        ),
      );
    }

    Widget section(String label) => Padding(
          padding: const EdgeInsets.only(bottom: AppSpacing.sm),
          child: Text(label.toUpperCase(), style: text.labelSmall?.copyWith(color: AppColors.muted, letterSpacing: 1.2)),
        );

    return Scaffold(
      body: SafeArea(
        child: ListView(
          padding: const EdgeInsets.all(AppSpacing.lg),
          children: [
            Row(
              children: [
                const RoundBackButton(),
                const Spacer(),
                TextButton(
                  onPressed: all.any((n) => !n.isRead) ? () => act(notifier.markAllRead) : null,
                  child: const Text(AppStrings.markAllRead),
                ),
              ],
            ),
            AppSpacing.gapSm,
            Text(AppStrings.notifications, style: text.displayMedium),
            AppSpacing.gapLg,
            if (async.isLoading && all.isEmpty) const LoadingView(rows: 4),
            if (async.hasError && all.isEmpty)
              ErrorView(message: errorMessage(async.error!), onRetry: () => ref.invalidate(notificationsProvider)),
            if (async.hasValue && all.isEmpty)
              Text(AppStrings.noNotificationsYet, style: text.bodyLarge?.copyWith(color: AppColors.muted)),
            if (today.isNotEmpty) section(AppStrings.today),
            for (final (i, n) in today.indexed) item(n, i),
            if (earlier.isNotEmpty) section(AppStrings.earlier),
            for (final (i, n) in earlier.indexed) item(n, i + today.length),
          ],
        ),
      ),
    );
  }
}
