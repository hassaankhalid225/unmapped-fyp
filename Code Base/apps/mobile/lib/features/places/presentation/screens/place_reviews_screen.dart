import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../../../core/constants/app_strings.dart';
import '../../../../core/dummy/dummy_data.dart';
import '../../../../core/theme/app_colors.dart';
import '../../../../core/theme/app_spacing.dart';
import '../../../../core/widgets/controls.dart';
import '../../../../core/widgets/motion.dart';
import '../../../../shared/models/json.dart';
import '../../../account/data/user_data.dart';
import '../providers/places_providers.dart';

/// Score and rating bars on the left, then reviews as speech bubbles.
class PlaceReviewsScreen extends ConsumerWidget {
  const PlaceReviewsScreen({super.key, required this.placeId});
  final String placeId;

  static const _stars = 5;
  static const _barHeight = 7.0;
  static const _bubbleTail = Radius.circular(AppRadius.sm / 2);

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final text = Theme.of(context).textTheme;
    final place = ref.watch(placeDetailProvider(placeId));
    final mine = ref.watch(userDataProvider).items(UserKeys.reviews).where((r) => r['place_id'] == placeId).toList();
    final others = ref.watch(dummyDataProvider).reviewsFor(placeId);
    final ratings = [...mine.map((r) => r.integer('rating')), ...others.map((r) => r.integer('rating'))];
    int countOf(int star) => ratings.where((r) => r == star).length;
    final average = place.ratingAvg ?? 0;

    Widget bubble(String author, int rating, String when, String body, {bool own = false}) => Padding(
          padding: const EdgeInsets.only(bottom: AppSpacing.md),
          child: Column(
            crossAxisAlignment: own ? CrossAxisAlignment.end : CrossAxisAlignment.start,
            children: [
              Container(
                padding: const EdgeInsets.all(AppSpacing.md),
                decoration: BoxDecoration(
                  color: own ? AppColors.tealMist : AppColors.white,
                  borderRadius: BorderRadius.only(
                    topLeft: const Radius.circular(AppRadius.lg),
                    topRight: const Radius.circular(AppRadius.lg),
                    bottomLeft: own ? const Radius.circular(AppRadius.lg) : _bubbleTail,
                    bottomRight: own ? _bubbleTail : const Radius.circular(AppRadius.lg),
                  ),
                ),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Row(
                      mainAxisSize: MainAxisSize.min,
                      children: [
                        for (var i = 0; i < _stars; i++)
                          Icon(Icons.star_rounded, size: 16, color: i < rating ? AppColors.marigold : AppColors.contour),
                      ],
                    ),
                    if (body.isNotEmpty) ...[const SizedBox(height: AppSpacing.xxs), Text(body, style: text.bodyLarge)],
                  ],
                ),
              ),
              const SizedBox(height: AppSpacing.xxs),
              Text('$author, $when', style: text.bodySmall),
            ],
          ),
        );

    return Scaffold(
      body: SafeArea(
        child: ListView(
          padding: const EdgeInsets.all(AppSpacing.lg),
          children: [
            const Align(alignment: Alignment.centerLeft, child: RoundBackButton()),
            AppSpacing.gapSm,
            Text(place.name, style: text.titleMedium?.copyWith(color: AppColors.muted)),
            Text(AppStrings.reviews, style: text.displayMedium),
            AppSpacing.gapMd,
            Reveal(
              child: Row(
                children: [
                  Column(
                    children: [
                      Text(average.toStringAsFixed(1), style: text.displayLarge?.copyWith(color: AppColors.teal)),
                      Text(AppStrings.reviewsCount(place.ratingCount), style: text.bodySmall),
                    ],
                  ),
                  AppSpacing.gapLg,
                  Expanded(
                    child: Column(
                      children: [
                        for (var star = _stars; star >= 1; star--)
                          Padding(
                            padding: const EdgeInsets.symmetric(vertical: 2),
                            child: Row(
                              children: [
                                SizedBox(width: AppSpacing.md, child: Text('$star', style: text.labelSmall)),
                                Expanded(
                                  child: ClipRRect(
                                    borderRadius: AppRadius.chip,
                                    child: Container(
                                      height: _barHeight,
                                      color: AppColors.contour,
                                      alignment: Alignment.centerLeft,
                                      child: FractionallySizedBox(
                                        widthFactor: ratings.isEmpty ? 0 : countOf(star) / ratings.length,
                                        child: Container(color: AppColors.marigold),
                                      ),
                                    ),
                                  ),
                                ),
                              ],
                            ),
                          ),
                      ],
                    ),
                  ),
                ],
              ),
            ),
            AppSpacing.gapXl,
            for (final r in mine)
              bubble(AppStrings.you, r.integer('rating'), AppStrings.daysAgo(0), r.strOrNull('body') ?? '', own: true),
            for (final (i, r) in others.indexed)
              Reveal(
                index: i + 1,
                child: bubble(r.str('author'), r.integer('rating'), AppStrings.daysAgo(r.integer('days_ago')), r.str('body')),
              ),
          ],
        ),
      ),
    );
  }
}
