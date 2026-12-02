import 'package:flutter/material.dart' hide Badge;
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../../../core/constants/app_strings.dart';
import '../../../../core/theme/app_colors.dart';
import '../../../../core/theme/app_spacing.dart';
import '../../../../core/widgets/controls.dart';
import '../../../../core/widgets/motion.dart';
import '../../../../core/widgets/state_views.dart';
import '../../data/achievements_repository.dart';

/// Maps the API's semantic icon keys to Material icons (unknown keys get a star).
IconData badgeIcon(String key) => switch (key) {
      'flag' => Icons.flag_rounded,
      'hiking' => Icons.hiking_rounded,
      'category' => Icons.category_rounded,
      'landscape' => Icons.landscape_rounded,
      'water' => Icons.water_rounded,
      'explore' => Icons.explore_rounded,
      'travel_explore' => Icons.travel_explore_rounded,
      'military_tech' => Icons.military_tech_rounded,
      'rate_review' => Icons.rate_review_rounded,
      'verified' => Icons.verified_rounded,
      'add_location' => Icons.add_location_alt_rounded,
      'map' => Icons.map_rounded,
      'event' => Icons.event_available_rounded,
      'luggage' => Icons.luggage_rounded,
      'groups' => Icons.groups_rounded,
      _ => Icons.star_rounded,
    };

class AchievementsScreen extends ConsumerWidget {
  const AchievementsScreen({super.key});

  static const _columns = 3;

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final text = Theme.of(context).textTheme;
    final value = ref.watch(achievementsProvider);
    return Scaffold(
      body: SafeArea(
        child: RefreshIndicator(
          onRefresh: () => ref.refresh(achievementsProvider.future),
          child: ListView(
            padding: const EdgeInsets.all(AppSpacing.lg),
            children: [
              const Align(alignment: Alignment.centerLeft, child: RoundBackButton()),
              AppSpacing.gapSm,
              Text(AppStrings.achievements, style: text.displaySmall),
              Text(AppStrings.achievementsBody, style: text.bodyMedium?.copyWith(color: AppColors.muted)),
              AppSpacing.gapLg,
              AsyncValueView(
                value: value,
                onRetry: () => ref.invalidate(achievementsProvider),
                loading: const LoadingView(rows: 3, rowHeight: 110),
                data: (a) => Column(
                  crossAxisAlignment: CrossAxisAlignment.stretch,
                  children: [
                    Reveal(child: _LevelCard(a: a)),
                    for (final MapEntry(key: group, value: badges) in a.byGroup.entries) ...[
                      AppSpacing.gapLg,
                      Text(AppStrings.badgeGroups[group] ?? group, style: text.titleLarge),
                      AppSpacing.gapSm,
                      GridView.count(
                        crossAxisCount: _columns,
                        shrinkWrap: true,
                        physics: const NeverScrollableScrollPhysics(),
                        mainAxisSpacing: AppSpacing.sm,
                        crossAxisSpacing: AppSpacing.sm,
                        childAspectRatio: 0.72,
                        children: [
                          for (final (i, b) in badges.indexed) Reveal(index: i, child: _BadgeTile(badge: b)),
                        ],
                      ),
                    ],
                  ],
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }
}

class _LevelCard extends StatelessWidget {
  const _LevelCard({required this.a});
  final Achievements a;

  @override
  Widget build(BuildContext context) {
    final text = Theme.of(context).textTheme;
    final soft = text.bodyMedium?.copyWith(color: AppColors.white.withValues(alpha: 0.85));
    return Container(
      padding: const EdgeInsets.all(AppSpacing.lg),
      decoration: BoxDecoration(
        borderRadius: AppRadius.card,
        gradient: const LinearGradient(
          colors: [AppColors.forestGreenDark, AppColors.forestGreenLight],
          begin: Alignment.topLeft,
          end: Alignment.bottomRight,
        ),
      ),
      child: Row(
        children: [
          const CircleAvatar(
            radius: 30,
            backgroundColor: AppColors.marigold,
            child: Icon(Icons.workspace_premium_rounded, color: AppColors.ink, size: 32),
          ),
          AppSpacing.gapMd,
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(a.level, style: text.headlineSmall?.copyWith(color: AppColors.white)),
                Text(AppStrings.badgesEarned(a.earned, a.total), style: soft),
                AppSpacing.gapXs,
                ClipRRect(
                  borderRadius: AppRadius.chip,
                  child: LinearProgressIndicator(
                    value: a.total == 0 ? 0 : a.earned / a.total,
                    minHeight: 8,
                    backgroundColor: AppColors.white.withValues(alpha: 0.15),
                    color: AppColors.marigold,
                  ),
                ),
                AppSpacing.gapXs,
                Text(
                  a.nextLevel == null ? AppStrings.maxLevel : AppStrings.toNextLevel(a.badgesToNextLevel, a.nextLevel!),
                  style: soft,
                ),
              ],
            ),
          ),
        ],
      ),
    );
  }
}

class _BadgeTile extends StatelessWidget {
  const _BadgeTile({required this.badge});
  final Badge badge;

  @override
  Widget build(BuildContext context) {
    final text = Theme.of(context).textTheme;
    final b = badge;
    return Tooltip(
      message: b.description,
      triggerMode: TooltipTriggerMode.tap,
      child: Container(
        padding: const EdgeInsets.all(AppSpacing.sm),
        decoration: BoxDecoration(
          color: b.earned ? AppColors.marigoldSoft : AppColors.white,
          borderRadius: AppRadius.card,
          border: Border.all(color: b.earned ? AppColors.marigold : AppColors.cardBorder),
        ),
        child: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            CircleAvatar(
              radius: 24,
              backgroundColor: b.earned ? AppColors.marigold : AppColors.lightGrey,
              child: Icon(badgeIcon(b.icon), color: b.earned ? AppColors.ink : AppColors.mutedLight),
            ),
            AppSpacing.gapXs,
            Text(
              b.title,
              textAlign: TextAlign.center,
              maxLines: 2,
              overflow: TextOverflow.ellipsis,
              style: text.labelMedium?.copyWith(color: b.earned ? AppColors.ink : AppColors.muted),
            ),
            const Spacer(),
            if (b.earned)
              Text(AppStrings.earned, style: text.labelSmall?.copyWith(color: AppColors.warning))
            else ...[
              ClipRRect(
                borderRadius: AppRadius.chip,
                child: LinearProgressIndicator(
                  value: b.fraction,
                  minHeight: 5,
                  backgroundColor: AppColors.lightGrey,
                  color: AppColors.tealSoft,
                ),
              ),
              const SizedBox(height: 2),
              Text(AppStrings.progressOf(b.progress, b.target), style: text.labelSmall),
            ],
          ],
        ),
      ),
    );
  }
}
