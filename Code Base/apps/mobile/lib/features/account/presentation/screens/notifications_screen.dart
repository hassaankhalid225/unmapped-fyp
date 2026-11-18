import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../../../core/constants/app_strings.dart';
import '../../../../core/dummy/dummy_data.dart';
import '../../../../core/theme/app_colors.dart';
import '../../../../core/theme/app_spacing.dart';
import '../../../../core/widgets/controls.dart';
import '../../../../core/widgets/motion.dart';
import '../../../../shared/models/json.dart';
import '../../data/user_data.dart';

/// An inbox on a vertical timeline, split into today and earlier.
class NotificationsScreen extends ConsumerWidget {
  const NotificationsScreen({super.key});

  static const _dot = 34.0;
  static const _hoursInDay = 24;

  (IconData, Color) _style(String kind) => switch (kind) {
        'alert' => (Icons.warning_amber_rounded, AppColors.danger),
        'weather' => (Icons.cloud_rounded, AppColors.info),
        'trip' => (Icons.route_rounded, AppColors.teal),
        _ => (Icons.auto_awesome_rounded, AppColors.marigold),
      };

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final text = Theme.of(context).textTheme;
    final all = ref.watch(dummyDataProvider).notifications;
    final user = ref.watch(userDataProvider);
    final read = user.ids(UserKeys.readNotifications);
    final notifier = ref.read(userDataProvider.notifier);
    final today = all.where((n) => n.integer('hours_ago') < _hoursInDay).toList();
    final earlier = all.where((n) => n.integer('hours_ago') >= _hoursInDay).toList();

    Widget item(Json n, int i) {
      final (icon, color) = _style(n.str('kind'));
      final unread = !read.contains(n.str('id'));
      return Reveal(
        index: i,
        child: InkWell(
          onTap: () => notifier.addId(UserKeys.readNotifications, n.str('id')),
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
                            Expanded(child: Text(n.str('title'), style: unread ? text.titleLarge : text.titleMedium)),
                            Text(AppStrings.hoursAgo(n.integer('hours_ago')), style: text.bodySmall),
                          ],
                        ),
                        Text(n.str('body'), style: text.bodyMedium?.copyWith(color: AppColors.muted)),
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
                  onPressed: () => notifier.set(UserKeys.readNotifications, all.map((n) => n.str('id')).toList()),
                  child: const Text(AppStrings.markAllRead),
                ),
              ],
            ),
            AppSpacing.gapSm,
            Text(AppStrings.notifications, style: text.displayMedium),
            AppSpacing.gapLg,
            if (all.isEmpty)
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
