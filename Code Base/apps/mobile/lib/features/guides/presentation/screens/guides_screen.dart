import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../../../../core/constants/app_strings.dart';
import '../../../../core/router/route_names.dart';
import '../../../../core/theme/app_colors.dart';
import '../../../../core/theme/app_spacing.dart';
import '../../../../core/utils/formatters.dart';
import '../../../../core/widgets/controls.dart';
import '../../../../core/widgets/motion.dart';
import '../../../../core/widgets/state_views.dart';
import '../../../../shared/models/region.dart';
import '../../../places/presentation/providers/places_providers.dart';
import '../../data/guides_repository.dart';
import '../providers/guides_providers.dart';

/// A featured guide in a large card, the rest as a price list.
class GuidesScreen extends ConsumerStatefulWidget {
  const GuidesScreen({super.key});

  @override
  ConsumerState<GuidesScreen> createState() => _GuidesScreenState();
}

class _GuidesScreenState extends ConsumerState<GuidesScreen> {
  String? _region;

  @override
  Widget build(BuildContext context) {
    final text = Theme.of(context).textTheme;
    final regions = ref.watch(regionsProvider).valueOrNull ?? const <Region>[];
    final async = ref.watch(guidesProvider);
    final guides = (async.valueOrNull ?? const <Guide>[]).where((g) => _region == null || g.regionId == _region).toList()
      ..sort((a, b) => b.rating.compareTo(a.rating));
    final top = guides.firstOrNull;
    final rest = guides.skip(1);

    return Scaffold(
      body: SafeArea(
        child: ListView(
          padding: const EdgeInsets.all(AppSpacing.lg),
          children: [
            const Align(alignment: Alignment.centerLeft, child: RoundBackButton()),
            AppSpacing.gapSm,
            Text(AppStrings.guidesTitle, style: text.displayMedium),
            Text(AppStrings.guidesBody, style: text.bodyLarge?.copyWith(color: AppColors.muted)),
            AppSpacing.gapMd,
            Wrap(
              spacing: AppSpacing.xs,
              children: [
                SelectPill(label: AppStrings.all, selected: _region == null, onTap: () => setState(() => _region = null)),
                for (final r in regions)
                  SelectPill(label: r.shortName, selected: _region == r.id, onTap: () => setState(() => _region = r.id)),
              ],
            ),
            AppSpacing.gapLg,
            if (async.isLoading && guides.isEmpty) const LoadingView(rows: 3, rowHeight: 96),
            if (async.hasError && guides.isEmpty)
              ErrorView(message: errorMessage(async.error!), onRetry: () => ref.invalidate(guidesProvider)),
            if (async.hasValue && guides.isEmpty) const EmptyView(message: AppStrings.noGuides, icon: Icons.hiking_rounded),
            if (top != null)
            Reveal(
              key: ValueKey(top.id),
              child: Pressable(
                label: top.name,
                onTap: () => context.push(Routes.guide(top.id)),
                child: Container(
                  padding: const EdgeInsets.all(AppSpacing.lg),
                  decoration: BoxDecoration(color: AppColors.teal, borderRadius: BorderRadius.circular(AppRadius.xl)),
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      const TagLabel(text: AppStrings.topPick, color: AppColors.marigold, ink: AppColors.ink),
                      AppSpacing.gapSm,
                      Text(top.name, style: text.displaySmall?.copyWith(color: AppColors.white)),
                      Text(top.speciality, style: text.bodyLarge?.copyWith(color: AppColors.white)),
                      AppSpacing.gapSm,
                      Text(
                        '★ ${top.rating}   ${AppStrings.perDay(Fmt.pkr(top.dailyRatePkr))}',
                        style: text.titleMedium?.copyWith(color: AppColors.white),
                      ),
                    ],
                  ),
                ),
              ),
            ),
            AppSpacing.gapMd,
            for (final g in rest)
              InkWell(
                onTap: () => context.push(Routes.guide(g.id)),
                child: Padding(
                  padding: const EdgeInsets.symmetric(vertical: AppSpacing.sm),
                  child: Row(
                    children: [
                      Expanded(
                        child: Column(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: [
                            Text(g.name, style: text.titleLarge),
                            Text('${g.speciality}, ★ ${g.rating}', style: text.bodySmall),
                          ],
                        ),
                      ),
                      Text(Fmt.pkr(g.dailyRatePkr), style: text.titleMedium?.copyWith(color: AppColors.teal)),
                    ],
                  ),
                ),
              ),
          ],
        ),
      ),
    );
  }
}
