import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../../../core/constants/app_strings.dart';
import '../../../../core/theme/app_colors.dart';
import '../../../../core/theme/app_spacing.dart';
import '../../../../core/widgets/controls.dart';
import '../../../../core/widgets/motion.dart';
import '../../../../core/widgets/state_views.dart';
import '../../data/places_repository.dart';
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
    final placeName = ref.watch(placeDetailProvider(placeId)).valueOrNull?.name ?? '';
    final reviewsAsync = ref.watch(placeReviewsProvider(placeId));
    final reviews = reviewsAsync.valueOrNull ?? const <PlaceReview>[];
    final ratings = [for (final r in reviews) r.rating];
    int countOf(int star) => ratings.where((r) => r == star).length;
    final average = ratings.isEmpty ? 0.0 : ratings.reduce((a, b) => a + b) / ratings.length;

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
              Text(when.isEmpty ? author : '$author, $when', style: text.bodySmall),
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
            Text(placeName, style: text.titleMedium?.copyWith(color: AppColors.muted)),
            Text(AppStrings.reviews, style: text.displayMedium),
            AppSpacing.gapMd,
            Reveal(
              child: Row(
                children: [
                  Column(
                    children: [
                      Text(average.toStringAsFixed(1), style: text.displayLarge?.copyWith(color: AppColors.teal)),
                      Text(AppStrings.reviewsCount(ratings.length), style: text.bodySmall),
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
            if (reviewsAsync.isLoading && reviews.isEmpty)
              const LoadingView(rows: 3)
            else if (reviewsAsync.hasError && reviews.isEmpty)
              ErrorView(
                message: errorMessage(reviewsAsync.error!),
                onRetry: () => ref.invalidate(placeReviewsProvider(placeId)),
              )
            else if (reviews.isEmpty)
              Text(AppStrings.noReviewsYet, style: text.bodyLarge?.copyWith(color: AppColors.muted)),
            for (final r in reviews)
              bubble(
                r.pending ? AppStrings.youPending : (r.authorName ?? AppStrings.traveller),
                r.rating,
                r.createdAt == null ? '' : AppStrings.daysAgo(DateTime.now().difference(r.createdAt!).inDays),
                r.body ?? '',
                own: r.pending,
              ),
          ],
        ),
      ),
    );
  }
}
