import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../../../../core/constants/app_strings.dart';
import '../../../../core/theme/app_colors.dart';
import '../../../../core/theme/app_spacing.dart';
import '../../../../core/widgets/controls.dart';
import '../../../../core/widgets/motion.dart';
import '../../../../core/widgets/state_views.dart';
import '../../data/companion_repository.dart';
import '../providers/companion_providers.dart';

/// Go / caution / no-go before leaving, then a packing list the traveller ticks off on the phone.
class ReadinessScreen extends ConsumerWidget {
  const ReadinessScreen({super.key, required this.tripId});
  final String tripId;

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final readiness = ref.watch(tripReadinessProvider(tripId));
    return Scaffold(
      body: SafeArea(
        child: AsyncValueView(
          value: readiness,
          onRetry: () => ref.invalidate(tripReadinessProvider(tripId)),
          loading: const LoadingView(rows: 5, rowHeight: 72),
          data: (r) => RefreshIndicator(
            onRefresh: () => ref.refresh(tripReadinessProvider(tripId).future),
            child: _Body(tripId: tripId, r: r),
          ),
        ),
      ),
    );
  }
}

({Color bg, Color fg, IconData icon, String label}) verdictStyle(ReadinessVerdict v) => switch (v) {
      ReadinessVerdict.go => (
          bg: AppColors.success,
          fg: AppColors.white,
          icon: Icons.check_circle_rounded,
          label: AppStrings.verdictGo,
        ),
      ReadinessVerdict.caution => (
          bg: AppColors.marigold,
          fg: AppColors.ink,
          icon: Icons.warning_amber_rounded,
          label: AppStrings.verdictCaution,
        ),
      ReadinessVerdict.noGo => (
          bg: AppColors.danger,
          fg: AppColors.white,
          icon: Icons.do_not_disturb_on_rounded,
          label: AppStrings.verdictNoGo,
        ),
    };

class _Body extends ConsumerWidget {
  const _Body({required this.tripId, required this.r});
  final String tripId;
  final TripReadiness r;

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final text = Theme.of(context).textTheme;
    final style = verdictStyle(r.verdict);
    final packed = ref.watch(packedItemsProvider(tripId));
    final total = r.allItems.length;
    final done = r.allItems.where((i) => packed.contains(i.key)).length;

    return ListView(
      padding: const EdgeInsets.fromLTRB(AppSpacing.lg, AppSpacing.lg, AppSpacing.lg, AppSpacing.xxxl),
      children: [
        const Align(alignment: Alignment.centerLeft, child: RoundBackButton()),
        AppSpacing.gapSm,
        Text(AppStrings.readinessTitle, style: text.displaySmall),
        AppSpacing.gapMd,
        Reveal(
          child: Container(
            padding: const EdgeInsets.all(AppSpacing.lg),
            decoration: BoxDecoration(color: style.bg, borderRadius: AppRadius.card),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Row(
                  children: [
                    Icon(style.icon, color: style.fg, size: 34),
                    AppSpacing.gapSm,
                    Expanded(child: Text(style.label, style: text.headlineMedium?.copyWith(color: style.fg))),
                  ],
                ),
                AppSpacing.gapXs,
                Text(r.headline, style: text.bodyLarge?.copyWith(color: style.fg)),
                if (r.minTempC != null || r.snowExpected) ...[
                  AppSpacing.gapSm,
                  Wrap(
                    spacing: AppSpacing.xs,
                    children: [
                      if (r.minTempC != null)
                        TagLabel(
                          text: AppStrings.coldest('${r.minTempC!.round()}°C'),
                          color: AppColors.white.withValues(alpha: 0.9),
                          ink: AppColors.ink,
                        ),
                      if (r.snowExpected)
                        TagLabel(
                          text: AppStrings.snowExpected,
                          color: AppColors.white.withValues(alpha: 0.9),
                          ink: AppColors.ink,
                        ),
                    ],
                  ),
                ],
                if (r.verdict == ReadinessVerdict.noGo) ...[
                  AppSpacing.gapSm,
                  OutlinedButton.icon(
                    style: OutlinedButton.styleFrom(foregroundColor: style.fg, side: BorderSide(color: style.fg)),
                    onPressed: () => context.pop(),
                    icon: const Icon(Icons.alt_route_rounded),
                    label: const Text(AppStrings.checkReroute),
                  ),
                ],
              ],
            ),
          ),
        ),
        if (!r.forecastAvailable) ...[
          AppSpacing.gapSm,
          Text(AppStrings.readinessNoForecast, style: text.bodySmall?.copyWith(color: AppColors.muted)),
        ],
        AppSpacing.gapLg,
        Text(AppStrings.whatWeChecked, style: text.titleLarge),
        AppSpacing.gapXs,
        for (final (i, reason) in r.reasons.indexed)
          Reveal(
            index: i.clamp(0, 8),
            child: ListTile(
              contentPadding: EdgeInsets.zero,
              leading: Icon(
                reason.isInfo ? Icons.info_outline_rounded : verdictStyle(reason.level).icon,
                color: reason.isInfo ? AppColors.info : verdictStyle(reason.level).bg,
              ),
              title: Text(reason.message, style: text.bodyMedium),
            ),
          ),
        AppSpacing.gapLg,
        Row(
          children: [
            Expanded(child: Text(AppStrings.packingList, style: text.titleLarge)),
            if (done > 0)
              TextButton(
                onPressed: () => ref.read(packedItemsProvider(tripId).notifier).clear(),
                child: const Text(AppStrings.resetPacking),
              ),
          ],
        ),
        Text(AppStrings.packedCount(done, total), style: text.bodySmall?.copyWith(color: AppColors.muted)),
        AppSpacing.gapXs,
        ClipRRect(
          borderRadius: AppRadius.chip,
          child: LinearProgressIndicator(
            value: total == 0 ? 0 : done / total,
            minHeight: 8,
            backgroundColor: AppColors.lightGrey,
            color: AppColors.teal,
          ),
        ),
        for (final section in r.packing) ...[
          AppSpacing.gapMd,
          Text(section.title.toUpperCase(), style: text.labelMedium?.copyWith(color: AppColors.muted)),
          for (final item in section.items)
            CheckboxListTile(
              contentPadding: EdgeInsets.zero,
              controlAffinity: ListTileControlAffinity.leading,
              value: packed.contains(item.key),
              onChanged: (_) => ref.read(packedItemsProvider(tripId).notifier).toggle(item.key),
              title: Text.rich(
                TextSpan(
                  text: item.label,
                  children: [
                    if (item.qty != null) TextSpan(text: '  ×${item.qty}', style: text.labelMedium),
                  ],
                ),
                style: packed.contains(item.key)
                    ? text.bodyLarge?.copyWith(decoration: TextDecoration.lineThrough, color: AppColors.muted)
                    : text.bodyLarge,
              ),
              subtitle: item.why == null ? null : Text(item.why!, style: text.bodySmall),
              secondary: item.essential
                  ? const TagLabel(text: AppStrings.essential, color: AppColors.marigoldSoft, ink: AppColors.warning)
                  : null,
            ),
        ],
        if (r.safetyTips.isNotEmpty) ...[
          AppSpacing.gapLg,
          Container(
            padding: const EdgeInsets.all(AppSpacing.md),
            decoration: BoxDecoration(color: AppColors.tealMist, borderRadius: AppRadius.card),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Row(
                  children: [
                    const Icon(Icons.health_and_safety_rounded, color: AppColors.tealDeep),
                    AppSpacing.gapXs,
                    Text(AppStrings.safetyTips, style: text.titleMedium?.copyWith(color: AppColors.tealDeep)),
                  ],
                ),
                AppSpacing.gapXs,
                for (final tip in r.safetyTips)
                  Padding(
                    padding: const EdgeInsets.only(top: AppSpacing.xxs),
                    child: Text('•  $tip', style: text.bodyMedium),
                  ),
              ],
            ),
          ),
        ],
      ],
    );
  }
}
