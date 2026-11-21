import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:share_plus/share_plus.dart';

import '../../../../core/constants/app_constants.dart';
import '../../../../core/constants/app_strings.dart';
import '../../../../core/router/route_names.dart';
import '../../../../core/theme/app_colors.dart';
import '../../../../core/theme/app_spacing.dart';
import '../../../../core/theme/app_typography.dart';
import '../../../../core/utils/formatters.dart';
import '../../../../core/utils/maps_launcher.dart';
import '../../../../core/widgets/motion.dart';
import '../../../../core/widgets/place_image.dart';
import '../../../../shared/models/place.dart';
import '../../../../core/network/api_exception.dart';
import '../../../../core/widgets/controls.dart';
import '../../../../core/widgets/state_views.dart';
import '../../data/places_repository.dart';
import '../providers/places_providers.dart';
import '../widgets/place_row.dart';
import '../../../../core/theme/app_overlay.dart';

class PlaceDetailScreen extends ConsumerWidget {
  const PlaceDetailScreen({super.key, required this.placeId});
  final String placeId;

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    return Scaffold(
      backgroundColor: AppColors.white,
      body: AsyncValueView(
        value: ref.watch(placeDetailProvider(placeId)),
        onRetry: () => ref.invalidate(placeDetailProvider(placeId)),
        loading: const SafeArea(
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Padding(padding: EdgeInsets.all(AppSpacing.md), child: RoundBackButton()),
              Expanded(child: LoadingView(rows: 5, rowHeight: 96)),
            ],
          ),
        ),
        data: (place) => _Body(place: place),
      ),
    );
  }
}

class _Body extends ConsumerStatefulWidget {
  const _Body({required this.place});
  final PlaceDetail place;

  @override
  ConsumerState<_Body> createState() => _BodyState();
}

class _BodyState extends ConsumerState<_Body> {
  int _activeTab = 0; // 0: Overview, 1: Details, 2: Reviews
  bool _isDescriptionExpanded = false;

  bool _checkingIn = false;

  /// Server-verified check-in from the phone's position; queued when offline.
  Future<void> _checkIn() async {
    if (_checkingIn) return;
    setState(() => _checkingIn = true);
    try {
      final result = await ref.read(checkInProvider)(widget.place.id);
      if (!mounted) return;
      if (result == null) return showSnack(context, AppStrings.locationUnavailable);
      showSnack(context, result == WriteResult.queued ? AppStrings.checkinQueued : AppStrings.checkedIn);
      await context.push<void>(Routes.review(widget.place.id, widget.place.name));
    } on ApiException catch (e) {
      if (mounted) showSnack(context, e.message);
    } finally {
      if (mounted) setState(() => _checkingIn = false);
    }
  }

  Future<void> _toggleSaved() async {
    try {
      final saved = await ref.read(wishlistProvider.notifier).toggle(widget.place);
      if (mounted) {
        showSnack(context, saved ? AppStrings.savedToWishlist(widget.place.name) : AppStrings.removedFromWishlist);
      }
    } on ApiException catch (e) {
      if (mounted) showSnack(context, e.message);
    }
  }

  Future<void> _navigate() => openDirections(widget.place.latLng);

  @override
  Widget build(BuildContext context) {
    final p = widget.place;
    final top = MediaQuery.paddingOf(context).top;
    final isSaved = ref.watch(savedPlaceIdsProvider).contains(p.id);

    return Stack(
      children: [
        // SCROLLABLE BODY
        SingleChildScrollView(
          padding: const EdgeInsets.only(bottom: 110),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              // FULL BLEED HERO PHOTO
              LightStatusBar(
                  child: SizedBox(
                height: 380 + top,
                child: Stack(
                  fit: StackFit.expand,
                  children: [
                    PlaceImage(
                      url: p.photos.isNotEmpty ? p.photos.first : p.thumbnail,
                      category: p.category,
                    ),

                    // Gradient Scrim
                    DecoratedBox(
                      decoration: BoxDecoration(
                        gradient: LinearGradient(
                          begin: Alignment.topCenter,
                          end: Alignment.bottomCenter,
                          colors: [
                            Colors.black.withValues(alpha: 0.5),
                            Colors.transparent,
                            Colors.black.withValues(alpha: 0.85),
                          ],
                          stops: const [0.0, 0.45, 1.0],
                        ),
                      ),
                    ),

                    // Top Floating Controls
                    Positioned(
                      top: top + 10,
                      left: AppSpacing.lg,
                      right: AppSpacing.lg,
                      child: Row(
                        mainAxisAlignment: MainAxisAlignment.spaceBetween,
                        children: [
                          Pressable(
                            label: 'Back',
                            onTap: () => context.pop(),
                            child: Container(
                              width: 42,
                              height: 42,
                              decoration: BoxDecoration(
                                color: Colors.black.withValues(alpha: 0.35),
                                shape: BoxShape.circle,
                                border: Border.all(color: Colors.white.withValues(alpha: 0.3)),
                              ),
                              child: const Icon(
                                Icons.chevron_left_rounded,
                                color: AppColors.white,
                                size: 26,
                              ),
                            ),
                          ),
                          Row(
                            children: [
                              Pressable(
                                label: 'Save',
                                onTap: _toggleSaved,
                                child: Container(
                                  width: 42,
                                  height: 42,
                                  decoration: BoxDecoration(
                                    color: Colors.black.withValues(alpha: 0.35),
                                    shape: BoxShape.circle,
                                    border: Border.all(color: Colors.white.withValues(alpha: 0.3)),
                                  ),
                                  child: Icon(
                                    isSaved ? Icons.favorite_rounded : Icons.favorite_border_rounded,
                                    color: isSaved ? AppColors.danger : AppColors.white,
                                    size: 20,
                                  ),
                                ),
                              ),
                              const SizedBox(width: 10),
                              Pressable(
                                label: 'Share',
                                onTap: () => SharePlus.instance.share(
                                  ShareParams(
                                    text: 'Explore ${p.name} in Pakistan on Unmapped! ${p.description ?? ''}',
                                    subject: p.name,
                                  ),
                                ),
                                child: Container(
                                  width: 42,
                                  height: 42,
                                  decoration: BoxDecoration(
                                    color: Colors.black.withValues(alpha: 0.35),
                                    shape: BoxShape.circle,
                                    border: Border.all(color: Colors.white.withValues(alpha: 0.3)),
                                  ),
                                  child: const Icon(
                                    Icons.ios_share_rounded,
                                    color: AppColors.white,
                                    size: 19,
                                  ),
                                ),
                              ),
                            ],
                          ),
                        ],
                      ),
                    ),

                    // Bottom Overlaid Title, Category & Rating
                    Positioned(
                      left: AppSpacing.lg,
                      right: AppSpacing.lg,
                      bottom: 34,
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          if (p.isHidden) ...[
                            Container(
                              padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 4),
                              decoration: BoxDecoration(
                                color: AppColors.forestGreen,
                                borderRadius: BorderRadius.circular(999),
                              ),
                              child: Row(
                                mainAxisSize: MainAxisSize.min,
                                children: [
                                  const Text('✨', style: TextStyle(fontSize: 12)),
                                  const SizedBox(width: 4),
                                  Text(
                                    'Verified Hidden Spot',
                                    style: AppTypography.sans(
                                      size: 11,
                                      weight: FontWeight.w700,
                                      color: AppColors.white,
                                    ),
                                  ),
                                ],
                              ),
                            ),
                            const SizedBox(height: 8),
                          ],
                          Text(
                            p.name,
                            style: AppTypography.serif(
                              size: 30,
                              weight: FontWeight.w700,
                              color: AppColors.white,
                              letterSpacing: -0.5,
                            ),
                          ),
                          if (p.nameUr != null) ...[
                            const SizedBox(height: 2),
                            Text(
                              p.nameUr!,
                              style: const TextStyle(
                                fontSize: 16,
                                color: Colors.white70,
                              ),
                              textDirection: TextDirection.rtl,
                            ),
                          ],
                          const SizedBox(height: 6),
                          Row(
                            children: [
                              const Icon(Icons.location_on_outlined, color: AppColors.white, size: 16),
                              const SizedBox(width: 4),
                              Text(
                                '${p.category.name.toUpperCase()} • ${AppStrings.safety(p.safetyTier)}',
                                style: AppTypography.sans(
                                  size: 13,
                                  weight: FontWeight.w500,
                                  color: AppColors.white.withValues(alpha: 0.9),
                                ),
                              ),
                              if (p.ratingAvg != null) ...[
                                const SizedBox(width: 14),
                                const Icon(Icons.star_rounded, color: AppColors.gold, size: 17),
                                const SizedBox(width: 4),
                                Text(
                                  '${p.ratingAvg!.toStringAsFixed(1)} (${p.ratingCount})',
                                  style: AppTypography.sans(
                                    size: 13,
                                    weight: FontWeight.w600,
                                    color: AppColors.white,
                                  ),
                                ),
                              ],
                            ],
                          ),
                        ],
                      ),
                    ),
                  ],
                ),
              )),

              // CURVED WHITE BODY
              Transform.translate(
                offset: const Offset(0, -18),
                child: Container(
                  decoration: const BoxDecoration(
                    color: AppColors.white,
                    borderRadius: BorderRadius.vertical(top: Radius.circular(26)),
                  ),
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      const SizedBox(height: 16),

                      // Tabs
                      Padding(
                        padding: AppSpacing.screenPadding,
                        child: Row(
                          children: [
                            for (final (i, label) in ['Overview', 'Details', 'Reviews'].indexed)
                              Padding(
                                padding: const EdgeInsets.only(right: 24),
                                child: Pressable(
                                  label: label,
                                  onTap: () => setState(() => _activeTab = i),
                                  child: Column(
                                    children: [
                                      Text(
                                        label,
                                        style: AppTypography.sans(
                                          size: 14,
                                          weight: _activeTab == i ? FontWeight.w700 : FontWeight.w500,
                                          color: _activeTab == i ? AppColors.forestGreen : AppColors.muted,
                                        ),
                                      ),
                                      const SizedBox(height: 6),
                                      AnimatedContainer(
                                        duration: const Duration(milliseconds: 200),
                                        height: 3,
                                        width: _activeTab == i ? 32 : 0,
                                        decoration: BoxDecoration(
                                          color: AppColors.forestGreen,
                                          borderRadius: BorderRadius.circular(999),
                                        ),
                                      ),
                                    ],
                                  ),
                                ),
                              ),
                          ],
                        ),
                      ),
                      const Divider(height: 1, color: AppColors.line),
                      const SizedBox(height: 20),

                      // TAB BODY
                      Padding(
                        padding: AppSpacing.screenPadding,
                        child: switch (_activeTab) {
                          0 => _buildOverview(),
                          1 => _buildDetails(),
                          2 => _buildReviews(),
                          _ => _buildOverview(),
                        },
                      ),
                    ],
                  ),
                ),
              ),
            ],
          ),
        ),

        // STICKY BOTTOM ACTION BAR (Price / Entry + Navigate & Check-in / Plan)
        Positioned(
          left: 0,
          right: 0,
          bottom: 0,
          child: Container(
            padding: const EdgeInsets.symmetric(horizontal: 20, vertical: 16),
            decoration: BoxDecoration(
              color: AppColors.white,
              boxShadow: [
                BoxShadow(
                  color: Colors.black.withValues(alpha: 0.08),
                  blurRadius: 16,
                  offset: const Offset(0, -4),
                ),
              ],
            ),
            child: SafeArea(
              top: false,
              child: Row(
                children: [
                  // Fee / Free
                  Column(
                    mainAxisSize: MainAxisSize.min,
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text(
                        p.entryFeePkr == 0 ? AppStrings.free : Fmt.pkr(p.entryFeePkr),
                        style: AppTypography.sans(
                          size: 20,
                          weight: FontWeight.w800,
                          color: AppColors.ink,
                        ),
                      ),
                      Text(
                        AppStrings.entryFee,
                        style: AppTypography.sans(
                          size: 12,
                          weight: FontWeight.w400,
                          color: AppColors.muted,
                        ),
                      ),
                    ],
                  ),
                  const Spacer(),

                  // Navigate Button
                  Pressable(
                    label: AppStrings.navigate,
                    onTap: _navigate,
                    child: Container(
                      padding: const EdgeInsets.symmetric(horizontal: 18, vertical: 14),
                      decoration: BoxDecoration(
                        color: AppColors.surfaceGrey,
                        borderRadius: BorderRadius.circular(999),
                        border: Border.all(color: AppColors.line),
                      ),
                      child: Row(
                        children: [
                          const Icon(Icons.navigation_rounded, color: AppColors.forestGreen, size: 18),
                          const SizedBox(width: 6),
                          Text(
                            AppStrings.navigate,
                            style: AppTypography.sans(
                              size: 14,
                              weight: FontWeight.w700,
                              color: AppColors.forestGreen,
                            ),
                          ),
                        ],
                      ),
                    ),
                  ),

                  const SizedBox(width: 10),

                  // Plan / Check-in Button (Forest green CTA)
                  Pressable(
                    label: AppStrings.iVisited,
                    onTap: _checkingIn ? null : _checkIn,
                    child: Container(
                      padding: const EdgeInsets.symmetric(horizontal: 22, vertical: 14),
                      decoration: BoxDecoration(
                        color: AppColors.forestGreen,
                        borderRadius: BorderRadius.circular(999),
                        boxShadow: [
                          BoxShadow(
                            color: AppColors.forestGreen.withValues(alpha: 0.3),
                            blurRadius: 12,
                            offset: const Offset(0, 4),
                          ),
                        ],
                      ),
                      child: Row(
                        children: [
                          Text(
                            AppStrings.iVisited,
                            style: AppTypography.sans(
                              size: 14,
                              weight: FontWeight.w700,
                              color: AppColors.white,
                            ),
                          ),
                          const SizedBox(width: 6),
                          const Icon(Icons.arrow_forward_rounded, color: AppColors.white, size: 16),
                        ],
                      ),
                    ),
                  ),
                ],
              ),
            ),
          ),
        ),
      ],
    );
  }

  Widget _buildOverview() {
    final p = widget.place;
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        // 4 Highlight Feature Cards
        Row(
          children: [
            _FeatureCard(
              icon: Icons.speed_rounded,
              title: AppStrings.access,
              subtitle: AppStrings.outOfFive(p.accessDifficulty),
            ),
            const SizedBox(width: 8),
            _FeatureCard(
              icon: Icons.timer_outlined,
              title: AppStrings.visitTime,
              subtitle: Fmt.duration(p.visitDurationMin * 60),
            ),
            const SizedBox(width: 8),
            _FeatureCard(
              icon: Icons.shield_outlined,
              title: 'Safety',
              subtitle: 'Tier ${p.safetyTier}',
            ),
            const SizedBox(width: 8),
            _FeatureCard(
              icon: Icons.verified_user_outlined,
              title: 'Confidence',
              subtitle: Fmt.percent(p.credibility),
            ),
          ],
        ),

        const SizedBox(height: 24),

        // About this spot
        Text(
          'About this spot',
          style: AppTypography.sans(size: 18, weight: FontWeight.w700, color: AppColors.ink),
        ),
        const SizedBox(height: 8),
        Text(
          p.description ?? 'A verified travel destination in Pakistan curated by Unmapped.',
          maxLines: _isDescriptionExpanded ? null : 3,
          overflow: _isDescriptionExpanded ? null : TextOverflow.ellipsis,
          style: AppTypography.sans(size: 14, height: 1.6, color: AppColors.muted),
        ),
        if ((p.description?.length ?? 0) > 120) ...[
          const SizedBox(height: 4),
          Pressable(
            label: _isDescriptionExpanded ? 'Read less' : 'Read more',
            onTap: () => setState(() => _isDescriptionExpanded = !_isDescriptionExpanded),
            child: Row(
              mainAxisSize: MainAxisSize.min,
              children: [
                Text(
                  _isDescriptionExpanded ? 'Read less' : 'Read more',
                  style: AppTypography.sans(size: 13, weight: FontWeight.w600, color: AppColors.forestGreen),
                ),
                const SizedBox(width: 4),
                Icon(
                  _isDescriptionExpanded ? Icons.keyboard_arrow_up_rounded : Icons.keyboard_arrow_down_rounded,
                  color: AppColors.forestGreen,
                  size: 18,
                ),
              ],
            ),
          ),
        ],

        const SizedBox(height: 24),

        // Best season strip
        Text(
          p.bestMonths.isEmpty ? AppStrings.bestMonthsAll : AppStrings.bestMonths,
          style: AppTypography.sans(size: 16, weight: FontWeight.w700, color: AppColors.ink),
        ),
        const SizedBox(height: 10),
        _MonthStrip(months: p.bestMonths),

        const SizedBox(height: 24),

        // Add to Trip CTA
        Pressable(
          label: 'Plan Trip Around This Spot',
          onTap: () {
            context.push(Routes.plan);
          },
          child: Container(
            padding: const EdgeInsets.all(16),
            decoration: BoxDecoration(
              color: AppColors.tealMist,
              borderRadius: BorderRadius.circular(16),
              border: Border.all(color: AppColors.forestGreen.withValues(alpha: 0.3)),
            ),
            child: Row(
              children: [
                const Icon(Icons.auto_awesome_rounded, color: AppColors.forestGreen),
                const SizedBox(width: 12),
                Expanded(
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text(
                        'Generate AI Itinerary',
                        style: AppTypography.sans(size: 14, weight: FontWeight.w700, color: AppColors.forestGreenDark),
                      ),
                      Text(
                        'Include ${p.name} with optimal timing & road route.',
                        style: AppTypography.sans(size: 12, color: AppColors.forestGreenDark.withValues(alpha: 0.8)),
                      ),
                    ],
                  ),
                ),
                const Icon(Icons.chevron_right_rounded, color: AppColors.forestGreen),
              ],
            ),
          ),
        ),
      ],
    );
  }

  Widget _buildDetails() {
    final p = widget.place;
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        _infoRow(Icons.near_me_outlined, AppStrings.whatsNearby, () => context.push(Routes.nearby(p.id))),
        const SizedBox(height: 10),
        _infoRow(
            Icons.rate_review_outlined, AppStrings.seeReviews(p.ratingCount), () => context.push(Routes.reviews(p.id))),
        _NearbySpots(place: p),
        if (p.photoCredit != null) ...[
          const SizedBox(height: 20),
          Text(AppStrings.photoBy(p.photoCredit!), style: AppTypography.sans(size: 12, color: AppColors.muted)),
        ],
      ],
    );
  }

  Widget _infoRow(IconData icon, String title, VoidCallback onTap) {
    return Pressable(
      label: title,
      onTap: onTap,
      child: Container(
        padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 14),
        decoration: BoxDecoration(
          color: AppColors.surfaceGrey,
          borderRadius: BorderRadius.circular(14),
        ),
        child: Row(
          children: [
            Icon(icon, color: AppColors.forestGreen, size: 20),
            const SizedBox(width: 12),
            Expanded(
                child: Text(title, style: AppTypography.sans(size: 14, weight: FontWeight.w600, color: AppColors.ink))),
            const Icon(Icons.chevron_right_rounded, color: AppColors.muted),
          ],
        ),
      ),
    );
  }

  Widget _buildReviews() {
    final p = widget.place;
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        if (p.ratingAvg == null || p.ratingCount == 0)
          Text(AppStrings.noReviewsYet, style: AppTypography.sans(size: 14, color: AppColors.muted))
        else
          Row(
            children: [
              Text(p.ratingAvg!.toStringAsFixed(1),
                  style: AppTypography.sans(size: 36, weight: FontWeight.w800, color: AppColors.ink)),
              const SizedBox(width: 14),
              Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Row(
                    children: [
                      for (int i = 0; i < 5; i++)
                        Icon(Icons.star_rounded,
                            color: i < p.ratingAvg!.round() ? AppColors.gold : AppColors.contour, size: 20),
                    ],
                  ),
                  Text(AppStrings.reviewsCount(p.ratingCount),
                      style: AppTypography.sans(size: 12, color: AppColors.muted)),
                ],
              ),
            ],
          ),
        const SizedBox(height: 16),
        Pressable(
          label: 'Write Review',
          onTap: () => context.push(Routes.review(p.id, p.name)),
          child: Container(
            width: double.infinity,
            padding: const EdgeInsets.symmetric(vertical: 12),
            decoration: BoxDecoration(
              color: AppColors.surfaceGrey,
              borderRadius: BorderRadius.circular(12),
              border: Border.all(color: AppColors.line),
            ),
            child: Center(
              child: Text(
                'Write a Review',
                style: AppTypography.sans(size: 14, weight: FontWeight.w600, color: AppColors.forestGreen),
              ),
            ),
          ),
        ),
      ],
    );
  }
}

class _FeatureCard extends StatelessWidget {
  const _FeatureCard({
    required this.icon,
    required this.title,
    required this.subtitle,
  });

  final IconData icon;
  final String title;
  final String subtitle;

  @override
  Widget build(BuildContext context) {
    return Expanded(
      child: Container(
        padding: const EdgeInsets.symmetric(vertical: 12, horizontal: 6),
        decoration: BoxDecoration(
          color: AppColors.surfaceGrey,
          borderRadius: BorderRadius.circular(16),
          border: Border.all(color: AppColors.cardBorder),
        ),
        child: Column(
          children: [
            Icon(icon, color: AppColors.forestGreen, size: 22),
            const SizedBox(height: 6),
            Text(
              title,
              maxLines: 1,
              overflow: TextOverflow.ellipsis,
              style: AppTypography.sans(size: 11, weight: FontWeight.w700, color: AppColors.ink),
            ),
            const SizedBox(height: 2),
            Text(
              subtitle,
              maxLines: 1,
              overflow: TextOverflow.ellipsis,
              style: AppTypography.sans(size: 10, weight: FontWeight.w500, color: AppColors.muted),
            ),
          ],
        ),
      ),
    );
  }
}

class _MonthStrip extends StatelessWidget {
  const _MonthStrip({required this.months});
  final List<int> months;

  @override
  Widget build(BuildContext context) {
    return Row(
      children: [
        for (final (i, letter) in AppStrings.monthLetters.indexed)
          Expanded(
            child: Builder(
              builder: (_) {
                final on = months.isEmpty || months.contains(i + 1);
                return Container(
                  height: AppSizes.monthCell,
                  margin: const EdgeInsets.symmetric(horizontal: 1.5),
                  alignment: Alignment.center,
                  decoration: BoxDecoration(
                    color: on ? AppColors.forestGreen : AppColors.tealMist,
                    borderRadius: BorderRadius.circular(AppRadius.sm - 1),
                  ),
                  child: Text(
                    letter,
                    style: TextStyle(
                      fontSize: 11,
                      fontWeight: FontWeight.w700,
                      color: on ? AppColors.white : AppColors.muted,
                    ),
                  ),
                );
              },
            ),
          ),
      ],
    );
  }
}

/// Other verified places within a few km (GET /places/nearby). Hidden when there are none.
class _NearbySpots extends ConsumerWidget {
  const _NearbySpots({required this.place});
  final PlaceDetail place;

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final nearby = ref.watch(nearbyPlacesProvider((place.lat, place.lng))).valueOrNull ?? const <PlaceSummary>[];
    final others = nearby.where((n) => n.id != place.id).take(AppConstants.nearbyPreviewLimit).toList();
    if (others.isEmpty) return const SizedBox.shrink();
    return Padding(
      padding: const EdgeInsets.only(top: AppSpacing.lg),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text(AppStrings.nearbySpots,
              style: AppTypography.sans(size: 16, weight: FontWeight.w700, color: AppColors.ink)),
          AppSpacing.gapSm,
          for (final n in others) PlaceRow(place: n),
        ],
      ),
    );
  }
}
