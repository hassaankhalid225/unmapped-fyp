import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../../../../core/constants/app_strings.dart';
import '../../../../core/theme/app_colors.dart';
import '../../../../core/theme/app_motion.dart';
import '../../../../core/theme/app_spacing.dart';
import '../../../../core/widgets/controls.dart';
import '../../../../core/widgets/motion.dart';
import '../../../../core/widgets/primary_button.dart';
import '../../../../core/network/api_exception.dart';
import '../../data/places_repository.dart';
import '../providers/places_providers.dart';

class ReviewScreen extends ConsumerStatefulWidget {
  const ReviewScreen({super.key, required this.placeId, this.placeName});
  final String placeId;
  final String? placeName;

  @override
  ConsumerState<ReviewScreen> createState() => _ReviewScreenState();
}

class _ReviewScreenState extends ConsumerState<ReviewScreen> {
  static const _maxStars = 5;

  final _body = TextEditingController();
  int _stars = 0;
  bool _busy = false;

  @override
  void dispose() {
    _body.dispose();
    super.dispose();
  }

  /// POST /places/{id}/reviews; queued for later when offline.
  Future<void> _post() async {
    if (_stars == 0) return showSnack(context, AppStrings.pickStars);
    setState(() => _busy = true);
    try {
      final result = await ref
          .read(placesRepositoryProvider)
          .review(widget.placeId, rating: _stars, body: _body.text.trim());
      ref.invalidate(placeReviewsProvider(widget.placeId));
      ref.invalidate(placeDetailProvider(widget.placeId));
      if (!mounted) return;
      showSnack(context, result == WriteResult.queued ? AppStrings.reviewQueued : AppStrings.reviewPosted);
      context.pop();
    } on ApiException catch (e) {
      if (mounted) showSnack(context, e.message);
    } finally {
      if (mounted) setState(() => _busy = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    final text = Theme.of(context).textTheme;
    final still = MediaQuery.disableAnimationsOf(context);
    final name = widget.placeName;

    return Scaffold(
      body: ListView(
        padding: EdgeInsets.zero,
        children: [
          Container(
            color: AppColors.teal,
            padding: EdgeInsets.fromLTRB(
              AppSpacing.xl,
              MediaQuery.paddingOf(context).top + AppSpacing.xl,
              AppSpacing.xl,
              AppSpacing.xl,
            ),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                TweenAnimationBuilder<double>(
                  tween: Tween(begin: still ? 1 : 0, end: 1),
                  duration: AppMotion.intro,
                  curve: AppMotion.pop,
                  builder: (_, t, child) => Transform.scale(scale: t, child: child),
                  child: const CircleAvatar(
                    radius: 26,
                    backgroundColor: AppColors.marigold,
                    child: Icon(Icons.check_rounded, size: 30, color: AppColors.ink),
                  ),
                ),
                AppSpacing.gapMd,
                Reveal(
                  index: 1,
                  child: Text(
                    name == null ? AppStrings.madeItFallback : AppStrings.madeIt(name),
                    style: text.displayMedium?.copyWith(color: AppColors.white),
                  ),
                ),
                AppSpacing.gapXs,
                Reveal(
                  index: 2,
                  child: Text(AppStrings.madeItBody, style: text.bodyMedium?.copyWith(color: AppColors.white)),
                ),
              ],
            ),
          ),
          Padding(
            padding: const EdgeInsets.all(AppSpacing.xl),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.stretch,
              children: [
                Reveal(index: 3, child: Text(AppStrings.howWasIt, style: text.headlineSmall)),
                AppSpacing.gapXs,
                Reveal(
                  index: 4,
                  child: Row(
                    children: [
                      for (var i = 1; i <= _maxStars; i++)
                        Pressable(
                          label: AppStrings.starLabel(i),
                          onTap: () => setState(() => _stars = i),
                          child: Padding(
                            padding: const EdgeInsets.only(right: AppSpacing.xs),
                            child: AnimatedScale(
                              scale: i == _stars ? 1.15 : 1,
                              duration: AppMotion.base,
                              curve: AppMotion.standard,
                              child: Icon(
                                Icons.star_rounded,
                                size: AppSizes.star,
                                color: i <= _stars ? AppColors.marigold : AppColors.contour,
                              ),
                            ),
                          ),
                        ),
                    ],
                  ),
                ),
                AppSpacing.gapLg,
                Reveal(index: 5, child: Text(AppStrings.tellNext, style: text.headlineSmall)),
                AppSpacing.gapXs,
                Reveal(
                  index: 6,
                  child: TextField(
                    controller: _body,
                    minLines: 4,
                    maxLines: 6,
                    maxLength: 2000,
                    decoration: const InputDecoration(hintText: AppStrings.tellNextHint, counterText: ''),
                  ),
                ),
                AppSpacing.gapLg,
                PrimaryButton(label: AppStrings.postReview, loading: _busy, onPressed: _post),
                TextButton(onPressed: () => context.pop(), child: const Text(AppStrings.notNow)),
              ],
            ),
          ),
        ],
      ),
    );
  }
}
