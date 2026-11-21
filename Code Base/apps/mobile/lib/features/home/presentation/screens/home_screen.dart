import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../../../../core/constants/app_strings.dart';
import '../../../../core/constants/asset_paths.dart';
import '../../../../core/router/route_names.dart';
import '../../../../core/theme/app_colors.dart';
import '../../../../core/theme/app_spacing.dart';
import '../../../../core/theme/app_typography.dart';
import '../../../../core/widgets/badges.dart';
import '../../../../core/widgets/controls.dart';
import '../../../../core/widgets/motion.dart';
import '../../../../core/network/api_exception.dart';
import '../../../../core/widgets/state_views.dart';
import '../../../../shared/models/place.dart';
import '../../../../shared/models/region.dart';
import '../../../places/presentation/providers/places_providers.dart';
import '../../data/experiences_repository.dart';
import '../providers/experiences_providers.dart';
import '../../../../core/theme/app_overlay.dart';

class HomeScreen extends ConsumerWidget {
  const HomeScreen({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final topInset = MediaQuery.paddingOf(context).top;
    final popularAsync = ref.watch(featuredExperiencesProvider);
    final popular = popularAsync.valueOrNull ?? const <ExperienceItem>[];
    final hiddenSpots = ref.watch(hiddenPlacesProvider).valueOrNull ?? const <PlaceSummary>[];
    final savedPlaceIds = ref.watch(savedPlaceIdsProvider);
    final regions = ref.watch(regionsProvider).valueOrNull ?? const <Region>[];

    Future<void> toggleSpot(PlaceSummary spot) async {
      final messenger = ScaffoldMessenger.of(context)..hideCurrentSnackBar();
      try {
        final saved = await ref.read(wishlistProvider.notifier).toggle(spot);
        messenger.showSnackBar(
          SnackBar(
            backgroundColor: AppColors.forestGreenDark,
            behavior: SnackBarBehavior.floating,
            shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(12)),
            content: Text(saved ? AppStrings.savedToWishlist(spot.name) : AppStrings.removedFromWishlist),
          ),
        );
      } on ApiException catch (e) {
        messenger.showSnackBar(SnackBar(content: Text(e.message)));
      }
    }

    return Scaffold(
      backgroundColor: AppColors.snow,
      body: SingleChildScrollView(
        padding: const EdgeInsets.only(bottom: AppSizes.navClearance),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            // HERO SECTION (Dark Atmospheric Pakistan Mountains)
            LightStatusBar(
                child: SizedBox(
              height: 430 + topInset,
              child: Stack(
                fit: StackFit.expand,
                children: [
                  // Scenic Dark Mountain Background
                  Image.asset(
                    AssetPaths.sceneKalam,
                    fit: BoxFit.cover,
                  ),
                  // Dark Vignette & Gradient Overlay
                  DecoratedBox(
                    decoration: BoxDecoration(
                      gradient: LinearGradient(
                        begin: Alignment.topCenter,
                        end: Alignment.bottomCenter,
                        colors: [
                          Colors.black.withValues(alpha: 0.65),
                          Colors.black.withValues(alpha: 0.35),
                          Colors.black.withValues(alpha: 0.8),
                        ],
                        stops: const [0.0, 0.45, 1.0],
                      ),
                    ),
                  ),

                  // Brand Bar & Actions
                  Positioned(
                    top: topInset + 12,
                    left: AppSpacing.lg,
                    right: AppSpacing.lg,
                    child: Row(
                      mainAxisAlignment: MainAxisAlignment.spaceBetween,
                      children: [
                        // Stylized Logo & App Title
                        Row(
                          children: [
                            Image.asset(
                              'assets/icons/logo_mark.png',
                              width: 26,
                              height: 26,
                            ),
                            const SizedBox(width: 8),
                            Text(
                              'Unmapped',
                              style: AppTypography.sans(
                                size: 20,
                                weight: FontWeight.w700,
                                color: AppColors.white,
                                letterSpacing: -0.4,
                              ),
                            ),
                          ],
                        ),
                        // Right Menu / SOS Button
                        Row(
                          children: [
                            RoundIconButton(
                              icon: Icons.notifications_none_rounded,
                              label: 'Notifications',
                              onTap: () => context.push(Routes.notifications),
                            ),
                            const SizedBox(width: 8),
                            RoundIconButton(
                              icon: Icons.sos_rounded,
                              label: AppStrings.emergency,
                              color: AppColors.danger,
                              onTap: () => context.push(Routes.emergency),
                            ),
                          ],
                        ),
                      ],
                    ),
                  ),

                  // Hero Text & Floating Search Bar
                  Positioned(
                    left: AppSpacing.lg,
                    right: AppSpacing.lg,
                    bottom: 24,
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        // Elegant Serif Headline
                        Reveal(
                          child: Text(
                            'Go beyond\nthe map.',
                            style: AppTypography.serif(
                              size: 44,
                              weight: FontWeight.w700,
                              height: 1.05,
                              color: AppColors.white,
                              letterSpacing: -1.0,
                            ),
                          ),
                        ),
                        const SizedBox(height: 10),
                        // Subtitle
                        Reveal(
                          index: 1,
                          child: Text(
                            'Discover places that stay\nwith you forever.',
                            style: AppTypography.sans(
                              size: 15,
                              weight: FontWeight.w400,
                              height: 1.4,
                              color: AppColors.white.withValues(alpha: 0.88),
                            ),
                          ),
                        ),
                        const SizedBox(height: 22),

                        // Floating Pill Search Bar (Where to next? ->)
                        Reveal(
                          index: 2,
                          child: Pressable(
                            label: 'Where to next?',
                            onTap: () => context.push(Routes.search),
                            child: Container(
                              height: 58,
                              padding: const EdgeInsets.only(left: 18, right: 8),
                              decoration: BoxDecoration(
                                color: AppColors.white,
                                borderRadius: BorderRadius.circular(999),
                                boxShadow: [
                                  BoxShadow(
                                    color: Colors.black.withValues(alpha: 0.18),
                                    blurRadius: 20,
                                    offset: const Offset(0, 8),
                                  ),
                                ],
                              ),
                              child: Row(
                                children: [
                                  const Icon(
                                    Icons.search_rounded,
                                    color: AppColors.muted,
                                    size: 22,
                                  ),
                                  const SizedBox(width: 12),
                                  Expanded(
                                    child: Text(
                                      'Where to next?',
                                      style: AppTypography.sans(
                                        size: 15,
                                        weight: FontWeight.w500,
                                        color: AppColors.muted,
                                      ),
                                    ),
                                  ),
                                  // Forest Green Circular Forward Arrow
                                  Container(
                                    width: 44,
                                    height: 44,
                                    decoration: const BoxDecoration(
                                      color: AppColors.forestGreen,
                                      shape: BoxShape.circle,
                                    ),
                                    child: const Icon(
                                      Icons.arrow_forward_rounded,
                                      color: AppColors.white,
                                      size: 20,
                                    ),
                                  ),
                                ],
                              ),
                            ),
                          ),
                        ),
                      ],
                    ),
                  ),
                ],
              ),
            )),

            const SizedBox(height: 28),

            // POPULAR DESTINATIONS SECTION
            Padding(
              padding: AppSpacing.screenPadding,
              child: Row(
                mainAxisAlignment: MainAxisAlignment.spaceBetween,
                children: [
                  Text(
                    'Popular destinations',
                    style: AppTypography.sans(
                      size: 20,
                      weight: FontWeight.w700,
                      color: AppColors.ink,
                      letterSpacing: -0.3,
                    ),
                  ),
                  Pressable(
                    label: 'View all',
                    onTap: () => context.go(Routes.explore),
                    child: Text(
                      'View all',
                      style: AppTypography.sans(
                        size: 14,
                        weight: FontWeight.w600,
                        color: AppColors.forestGreen,
                      ),
                    ),
                  ),
                ],
              ),
            ),

            const SizedBox(height: 16),

            // Horizontal Carousel of Portrait Rounded Cards
            if (popularAsync.isLoading && popular.isEmpty)
              const SizedBox(height: 225, child: LoadingView(rows: 1, rowHeight: 200))
            else if (popularAsync.hasError && popular.isEmpty)
              ErrorView(message: errorMessage(popularAsync.error!), onRetry: () => ref.invalidate(experiencesProvider))
            else
              SizedBox(
                height: 225,
                child: ListView.separated(
                  scrollDirection: Axis.horizontal,
                  padding: AppSpacing.screenPadding,
                  itemCount: popular.length,
                  separatorBuilder: (_, __) => const SizedBox(width: 14),
                  itemBuilder: (context, index) {
                    final dest = popular[index];
                    return Reveal(
                      index: 3 + index,
                      child: _PopularDestinationCard(dest: dest),
                    );
                  },
                ),
              ),

            const SizedBox(height: 28),

            // AI ITINERARY BANNER / QUICK PLANNER ACTION
            Padding(
              padding: AppSpacing.screenPadding,
              child: Container(
                padding: const EdgeInsets.all(18),
                decoration: BoxDecoration(
                  color: AppColors.forestGreenDark,
                  borderRadius: BorderRadius.circular(22),
                  boxShadow: [
                    BoxShadow(
                      color: AppColors.forestGreenDark.withValues(alpha: 0.15),
                      blurRadius: 18,
                      offset: const Offset(0, 6),
                    ),
                  ],
                ),
                child: Row(
                  children: [
                    Container(
                      width: 52,
                      height: 52,
                      decoration: BoxDecoration(
                        color: AppColors.white.withValues(alpha: 0.12),
                        borderRadius: BorderRadius.circular(16),
                      ),
                      child: const Icon(
                        Icons.auto_awesome_rounded,
                        color: AppColors.marigold,
                        size: 28,
                      ),
                    ),
                    const SizedBox(width: 16),
                    Expanded(
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          Text(
                            'AI Pakistan Itinerary',
                            style: AppTypography.sans(
                              size: 16,
                              weight: FontWeight.w700,
                              color: AppColors.white,
                            ),
                          ),
                          const SizedBox(height: 4),
                          Text(
                            'Realistic times, mountain routes & verified hidden gems.',
                            style: AppTypography.sans(
                              size: 13,
                              weight: FontWeight.w400,
                              color: AppColors.white.withValues(alpha: 0.8),
                            ),
                          ),
                        ],
                      ),
                    ),
                    Pressable(
                      label: 'Plan',
                      onTap: () => context.push(Routes.plan),
                      child: Container(
                        padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 10),
                        decoration: BoxDecoration(
                          color: AppColors.white,
                          borderRadius: BorderRadius.circular(999),
                        ),
                        child: Text(
                          'Plan Now',
                          style: AppTypography.sans(
                            size: 13,
                            weight: FontWeight.w700,
                            color: AppColors.forestGreen,
                          ),
                        ),
                      ),
                    ),
                  ],
                ),
              ),
            ),

            const SizedBox(height: 28),

            // VALLEYS (GET /regions) → valley page with live hazard alerts
            if (regions.isNotEmpty) ...[
              Padding(
                padding: AppSpacing.screenPadding,
                child: Wrap(
                  spacing: AppSpacing.xs,
                  runSpacing: AppSpacing.xs,
                  children: [
                    for (final r in regions)
                      ActionChip(
                        avatar: const Icon(Icons.landscape_rounded, size: 18, color: AppColors.forestGreen),
                        label: Text(r.name),
                        onPressed: () => context.push(Routes.valley(r.id)),
                      ),
                  ],
                ),
              ),
              const SizedBox(height: 28),
            ],

            // VERIFIED HIDDEN SPOTS SECTION
            if (hiddenSpots.isNotEmpty) ...[
              Padding(
                padding: AppSpacing.screenPadding,
                child: Row(
                  mainAxisAlignment: MainAxisAlignment.spaceBetween,
                  children: [
                    Row(
                      children: [
                        const Text(
                          'Verified Hidden Spots',
                          style: TextStyle(
                            fontSize: 20,
                            fontWeight: FontWeight.w700,
                            color: AppColors.ink,
                            letterSpacing: -0.3,
                          ),
                        ),
                        const SizedBox(width: 8),
                        Container(
                          padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 3),
                          decoration: BoxDecoration(
                            color: AppColors.forestGreen.withValues(alpha: 0.1),
                            borderRadius: BorderRadius.circular(999),
                          ),
                          child: const Text(
                            'Unmapped',
                            style: TextStyle(
                              fontSize: 11,
                              fontWeight: FontWeight.w700,
                              color: AppColors.forestGreen,
                            ),
                          ),
                        ),
                      ],
                    ),
                    Pressable(
                      label: 'Explore map',
                      onTap: () => context.push(Routes.map),
                      child: const Text(
                        'Map',
                        style: TextStyle(
                          fontSize: 14,
                          fontWeight: FontWeight.w600,
                          color: AppColors.forestGreen,
                        ),
                      ),
                    ),
                  ],
                ),
              ),
              const SizedBox(height: 14),
              SizedBox(
                height: 130,
                child: ListView.separated(
                  scrollDirection: Axis.horizontal,
                  padding: AppSpacing.screenPadding,
                  itemCount: hiddenSpots.length,
                  separatorBuilder: (_, __) => const SizedBox(width: 12),
                  itemBuilder: (context, index) {
                    final spot = hiddenSpots[index];
                    return Pressable(
                      label: spot.name,
                      onTap: () => context.push(Routes.place(spot.id)),
                      child: Container(
                        width: 220,
                        padding: const EdgeInsets.all(14),
                        decoration: BoxDecoration(
                          color: AppColors.white,
                          borderRadius: BorderRadius.circular(18),
                          border: Border.all(color: AppColors.cardBorder),
                          boxShadow: [
                            BoxShadow(
                              color: Colors.black.withValues(alpha: 0.03),
                              blurRadius: 10,
                              offset: const Offset(0, 4),
                            ),
                          ],
                        ),
                        child: Column(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          mainAxisAlignment: MainAxisAlignment.spaceBetween,
                          children: [
                            Row(
                              mainAxisAlignment: MainAxisAlignment.spaceBetween,
                              children: [
                                const HiddenBadge(compact: true),
                                Row(
                                  children: [
                                    Text(
                                      AppStrings.safety(spot.safetyTier),
                                      style: const TextStyle(
                                        fontSize: 11,
                                        fontWeight: FontWeight.w700,
                                        color: AppColors.forestGreen,
                                      ),
                                    ),
                                    const SizedBox(width: 8),
                                    GestureDetector(
                                      onTap: () => toggleSpot(spot),
                                      child: Icon(
                                        savedPlaceIds.contains(spot.id)
                                            ? Icons.favorite_rounded
                                            : Icons.favorite_border_rounded,
                                        color: savedPlaceIds.contains(spot.id) ? AppColors.danger : AppColors.muted,
                                        size: 18,
                                      ),
                                    ),
                                  ],
                                ),
                              ],
                            ),
                            Text(
                              spot.name,
                              maxLines: 2,
                              overflow: TextOverflow.ellipsis,
                              style: const TextStyle(
                                fontSize: 15,
                                fontWeight: FontWeight.w700,
                                color: AppColors.ink,
                              ),
                            ),
                            Row(
                              children: [
                                const Icon(Icons.verified_rounded, color: AppColors.forestGreen, size: 16),
                                const SizedBox(width: 4),
                                Text(
                                  '${(spot.credibility * 100).toInt()}% match',
                                  style: const TextStyle(
                                    fontSize: 12,
                                    fontWeight: FontWeight.w600,
                                    color: AppColors.forestGreen,
                                  ),
                                ),
                                const Spacer(),
                                const Text(
                                  'Explore ->',
                                  style: TextStyle(
                                    fontSize: 12,
                                    fontWeight: FontWeight.w600,
                                    color: AppColors.forestGreen,
                                  ),
                                ),
                              ],
                            ),
                          ],
                        ),
                      ),
                    );
                  },
                ),
              ),
            ],
          ],
        ),
      ),
    );
  }
}

/// A featured experience (GET /experiences) as a portrait card.
class _PopularDestinationCard extends ConsumerWidget {
  const _PopularDestinationCard({required this.dest});
  final ExperienceItem dest;

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final isSaved = ref.watch(savedExperiencesProvider).contains(dest.id);
    return Pressable(
      label: dest.title,
      onTap: () {
        context.push(Routes.experience(dest.id));
      },
      child: Container(
        width: 148,
        decoration: BoxDecoration(
          borderRadius: BorderRadius.circular(22),
          boxShadow: [
            BoxShadow(
              color: Colors.black.withValues(alpha: 0.1),
              blurRadius: 12,
              offset: const Offset(0, 6),
            ),
          ],
        ),
        child: ClipRRect(
          borderRadius: BorderRadius.circular(22),
          child: Stack(
            fit: StackFit.expand,
            children: [
              // Photo
              Image.asset(
                dest.heroAsset,
                fit: BoxFit.cover,
              ),

              // Gradient Scrim at bottom
              DecoratedBox(
                decoration: BoxDecoration(
                  gradient: LinearGradient(
                    begin: Alignment.topCenter,
                    end: Alignment.bottomCenter,
                    colors: [
                      Colors.transparent,
                      Colors.black.withValues(alpha: 0.3),
                      Colors.black.withValues(alpha: 0.85),
                    ],
                    stops: const [0.35, 0.65, 1.0],
                  ),
                ),
              ),

              // Top Right Bookmark Heart
              Positioned(
                top: 8,
                right: 8,
                child: GestureDetector(
                  onTap: () {
                    final saved = ref.read(savedExperiencesProvider.notifier).toggle(dest.id);
                    ScaffoldMessenger.of(context).hideCurrentSnackBar();
                    ScaffoldMessenger.of(context).showSnackBar(
                      SnackBar(
                        backgroundColor: AppColors.forestGreenDark,
                        behavior: SnackBarBehavior.floating,
                        shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(12)),
                        content: Text(saved ? AppStrings.savedToWishlist(dest.title) : AppStrings.removedFromWishlist),
                      ),
                    );
                  },
                  child: Container(
                    width: 30,
                    height: 30,
                    decoration: BoxDecoration(
                      color: Colors.black.withValues(alpha: 0.35),
                      shape: BoxShape.circle,
                    ),
                    child: Icon(
                      isSaved ? Icons.favorite_rounded : Icons.favorite_border_rounded,
                      color: isSaved ? AppColors.danger : AppColors.white,
                      size: 16,
                    ),
                  ),
                ),
              ),

              // Bottom Title & Meta
              Positioned(
                left: 12,
                right: 12,
                bottom: 14,
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(
                      dest.title,
                      style: AppTypography.sans(
                        size: 16,
                        weight: FontWeight.w700,
                        color: AppColors.white,
                      ),
                      maxLines: 1,
                      overflow: TextOverflow.ellipsis,
                    ),
                    const SizedBox(height: 2),
                    Text(
                      dest.location.isEmpty ? dest.subtitle : dest.location,
                      style: AppTypography.sans(
                        size: 12,
                        weight: FontWeight.w400,
                        color: AppColors.white.withValues(alpha: 0.8),
                      ),
                      maxLines: 1,
                      overflow: TextOverflow.ellipsis,
                    ),
                    const SizedBox(height: 6),
                    Row(
                      children: [
                        const Icon(
                          Icons.star_rounded,
                          color: AppColors.gold,
                          size: 15,
                        ),
                        const SizedBox(width: 4),
                        Text(
                          dest.rating.toStringAsFixed(1),
                          style: AppTypography.sans(
                            size: 12,
                            weight: FontWeight.w700,
                            color: AppColors.white,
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
