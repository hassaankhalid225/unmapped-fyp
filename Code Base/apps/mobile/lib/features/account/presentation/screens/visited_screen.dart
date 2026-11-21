import 'dart:math' as math;

import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../../../../core/constants/app_strings.dart';
import '../../../../core/router/route_names.dart';
import '../../../../core/theme/app_colors.dart';
import '../../../../core/theme/app_spacing.dart';
import '../../../../core/widgets/controls.dart';
import '../../../../core/widgets/motion.dart';
import '../../../../core/widgets/place_image.dart';
import '../../../../core/widgets/state_views.dart';
import '../../../places/presentation/providers/places_providers.dart';

/// A passport: every visited place is a round stamp, slightly askew.
class VisitedScreen extends ConsumerWidget {
  const VisitedScreen({super.key});

  static const _columns = 3;
  static const _tilt = 0.14;

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final text = Theme.of(context).textTheme;
    final passport = ref.watch(passportProvider);

    return Scaffold(
      backgroundColor: AppColors.tealMist,
      body: SafeArea(
        child: RefreshIndicator(
          onRefresh: () => ref.refresh(passportProvider.future),
          child: ListView(
            padding: const EdgeInsets.all(AppSpacing.lg),
            children: [
              const Align(alignment: Alignment.centerLeft, child: RoundBackButton()),
              AppSpacing.gapSm,
              Text(AppStrings.visitedTitle, style: text.displayMedium),
              AsyncValueView(
                value: passport,
                onRetry: () => ref.invalidate(passportProvider),
                data: (p) => Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(
                      [
                        '${p.totalVisits} ${AppStrings.stamps}',
                        AppStrings.hiddenFound(p.hiddenSpots),
                        if (p.tier.isNotEmpty) p.tier,
                      ].join(' · '),
                      style: text.titleMedium?.copyWith(color: AppColors.teal),
                    ),
                    AppSpacing.gapLg,
                    if (p.visits.isEmpty)
                      const EmptyView(message: AppStrings.visitedEmpty, icon: Icons.verified_outlined)
                    else
                      GridView.count(
                        crossAxisCount: _columns,
                        shrinkWrap: true,
                        physics: const NeverScrollableScrollPhysics(),
                        mainAxisSpacing: AppSpacing.md,
                        crossAxisSpacing: AppSpacing.md,
                        children: [
                          for (final (i, v) in p.visits.indexed)
                            Reveal(
                              index: i,
                              child: Transform.rotate(
                                angle: math.sin(i * 2.3) * _tilt,
                                child: Pressable(
                                  label: v.placeName,
                                  onTap: () => context.push(Routes.place(v.placeId)),
                                  child: Container(
                                    padding: const EdgeInsets.all(AppSpacing.xxs),
                                    decoration: BoxDecoration(
                                      shape: BoxShape.circle,
                                      border: Border.all(color: v.isHidden ? AppColors.marigold : AppColors.teal, width: 3),
                                    ),
                                    child: ClipOval(child: PlaceImage(url: null, category: v.category)),
                                  ),
                                ),
                              ),
                            ),
                        ],
                      ),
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
