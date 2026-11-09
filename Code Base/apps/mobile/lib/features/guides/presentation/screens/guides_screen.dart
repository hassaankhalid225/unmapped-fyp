import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../../../../core/constants/app_strings.dart';
import '../../../../core/dummy/dummy_data.dart';
import '../../../../core/router/route_names.dart';
import '../../../../core/theme/app_colors.dart';
import '../../../../core/theme/app_spacing.dart';
import '../../../../core/utils/formatters.dart';
import '../../../../core/widgets/controls.dart';
import '../../../../core/widgets/motion.dart';
import '../../../../shared/models/json.dart';
import '../../../trips/presentation/providers/trips_providers.dart';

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
    final regions = ref.watch(regionsProvider);
    final guides = ref.watch(dummyDataProvider).guides.where((g) => _region == null || g.str('region_id') == _region).toList()
      ..sort((a, b) => b.dbl('rating').compareTo(a.dbl('rating')));
    final top = guides.first;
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
            Reveal(
              key: ValueKey(top.str('id')),
              child: Pressable(
                label: top.str('name'),
                onTap: () => context.push(Routes.guide(top.str('id'))),
                child: Container(
                  padding: const EdgeInsets.all(AppSpacing.lg),
                  decoration: BoxDecoration(color: AppColors.teal, borderRadius: BorderRadius.circular(AppRadius.xl)),
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      const TagLabel(text: AppStrings.topPick, color: AppColors.marigold, ink: AppColors.ink),
                      AppSpacing.gapSm,
                      Text(top.str('name'), style: text.displaySmall?.copyWith(color: AppColors.white)),
                      Text(top.str('speciality'), style: text.bodyLarge?.copyWith(color: AppColors.white)),
                      AppSpacing.gapSm,
                      Text(
                        '★ ${top.dbl('rating')}   ${AppStrings.perDay(Fmt.pkr(top.integer('price_pkr_day')))}',
                        style: text.titleMedium?.copyWith(color: AppColors.white),
                      ),
                    ],
                  ),
                ),
              ),
            ),
            AppSpacing.gapMd,
            for (final Json g in rest)
              InkWell(
                onTap: () => context.push(Routes.guide(g.str('id'))),
                child: Padding(
                  padding: const EdgeInsets.symmetric(vertical: AppSpacing.sm),
                  child: Row(
                    children: [
                      Expanded(
                        child: Column(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: [
                            Text(g.str('name'), style: text.titleLarge),
                            Text('${g.str('speciality')}, ★ ${g.dbl('rating')}', style: text.bodySmall),
                          ],
                        ),
                      ),
                      Text(Fmt.pkr(g.integer('price_pkr_day')), style: text.titleMedium?.copyWith(color: AppColors.teal)),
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
