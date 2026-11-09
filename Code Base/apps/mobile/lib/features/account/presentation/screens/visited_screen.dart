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
import '../../../../shared/models/json.dart';
import '../../../places/data/places_repository.dart';
import '../../data/user_data.dart';

/// A passport: every visited place is a round stamp, slightly askew.
class VisitedScreen extends ConsumerWidget {
  const VisitedScreen({super.key});

  static const _columns = 3;
  static const _tilt = 0.14;

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final text = Theme.of(context).textTheme;
    final user = ref.watch(userDataProvider);
    final repo = ref.watch(placesRepositoryProvider);
    final places = user.ids(UserKeys.visited).map(repo.detail).toList();
    final reviews = user.items(UserKeys.reviews);

    return Scaffold(
      backgroundColor: AppColors.tealMist,
      body: SafeArea(
        child: ListView(
          padding: const EdgeInsets.all(AppSpacing.lg),
          children: [
            const Align(alignment: Alignment.centerLeft, child: RoundBackButton()),
            AppSpacing.gapSm,
            Text(AppStrings.visitedTitle, style: text.displayMedium),
            Text('${places.length} ${AppStrings.stamps}', style: text.titleMedium?.copyWith(color: AppColors.teal)),
            AppSpacing.gapLg,
            if (places.isEmpty)
              const EmptyView(message: AppStrings.visitedEmpty, icon: Icons.verified_outlined)
            else
              GridView.count(
                crossAxisCount: _columns,
                shrinkWrap: true,
                physics: const NeverScrollableScrollPhysics(),
                mainAxisSpacing: AppSpacing.md,
                crossAxisSpacing: AppSpacing.md,
                children: [
                  for (final (i, p) in places.indexed)
                    Reveal(
                      index: i,
                      child: Transform.rotate(
                        angle: math.sin(i * 2.3) * _tilt,
                        child: Pressable(
                          label: p.name,
                          onTap: () => context.push(Routes.place(p.id)),
                          child: Container(
                            padding: const EdgeInsets.all(AppSpacing.xxs),
                            decoration: BoxDecoration(
                              shape: BoxShape.circle,
                              border: Border.all(color: AppColors.teal, width: 3),
                            ),
                            child: ClipOval(child: PlaceImage(url: p.thumbnail, category: p.category)),
                          ),
                        ),
                      ),
                    ),
                ],
              ),
            if (reviews.isNotEmpty) ...[
              AppSpacing.gapXl,
              Text(AppStrings.yourReviews, style: text.headlineSmall),
              AppSpacing.gapSm,
              for (final Json r in reviews)
                Padding(
                  padding: const EdgeInsets.only(bottom: AppSpacing.sm),
                  child: Text.rich(
                    TextSpan(
                      children: [
                        TextSpan(text: '${r.strOrNull('place_name') ?? ''}  ', style: text.titleMedium),
                        TextSpan(text: '${'★' * r.integer('rating')}\n', style: text.titleMedium?.copyWith(color: AppColors.teal)),
                        TextSpan(text: r.strOrNull('body') ?? '', style: text.bodyMedium),
                      ],
                    ),
                  ),
                ),
            ],
          ],
        ),
      ),
    );
  }
}
