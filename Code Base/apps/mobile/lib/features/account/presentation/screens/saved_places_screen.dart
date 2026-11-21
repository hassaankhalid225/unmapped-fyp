import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../../../../core/network/api_exception.dart';
import '../../../../core/router/route_names.dart';
import '../../../../core/theme/app_colors.dart';
import '../../../../core/theme/app_spacing.dart';
import '../../../../core/theme/app_typography.dart';
import '../../../../core/widgets/controls.dart';
import '../../../../core/widgets/motion.dart';
import '../../../../core/widgets/place_image.dart';
import '../../../../core/widgets/state_views.dart';
import '../../../../shared/models/place.dart';
import '../../../../shared/models/region.dart';
import '../../../home/data/experiences_repository.dart';
import '../../../home/presentation/providers/experiences_providers.dart';
import '../../../places/presentation/providers/places_providers.dart';
import '../../../trips/presentation/providers/trips_providers.dart';

/// Luxury Editorial Wishlist Screen for Unmapped
/// Supports both Curated Expeditions (experiences) and Hidden Mountain Spots.
class SavedPlacesScreen extends ConsumerStatefulWidget {
  const SavedPlacesScreen({super.key});

  @override
  ConsumerState<SavedPlacesScreen> createState() => _SavedPlacesScreenState();
}

class _SavedPlacesScreenState extends ConsumerState<SavedPlacesScreen>
    with SingleTickerProviderStateMixin {
  late final TabController _tabController;

  @override
  void initState() {
    super.initState();
    _tabController = TabController(length: 2, vsync: this);
  }

  @override
  void dispose() {
    _tabController.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    // Saved expeditions: ids kept on this phone, details from GET /experiences.
    final savedExperienceIds = ref.watch(savedExperiencesProvider);
    final experiencesAsync = ref.watch(experiencesProvider);
    final savedExperiences = (experiencesAsync.valueOrNull ?? const <ExperienceItem>[])
        .where((e) => savedExperienceIds.contains(e.id))
        .toList();

    // Saved places: GET /users/me/saved-places.
    final placesAsync = ref.watch(wishlistProvider);
    final savedPlaces = placesAsync.valueOrNull ?? const <PlaceSummary>[];

    final canPop = context.canPop();

    return Scaffold(
      backgroundColor: AppColors.snow,
      body: SafeArea(
        bottom: false,
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            // Top Bar
            Padding(
              padding: const EdgeInsets.fromLTRB(AppSpacing.md, AppSpacing.sm, AppSpacing.lg, 0),
              child: Row(
                children: [
                  if (canPop) ...[
                    const RoundBackButton(),
                    AppSpacing.gapSm,
                  ],
                  Expanded(
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Text(
                          'Your Wishlist',
                          style: AppTypography.serif(
                            size: 28,
                            weight: FontWeight.w700,
                            color: AppColors.ink,
                          ),
                        ),
                        AppSpacing.gapXs,
                        Text(
                          'Curated expeditions & hidden mountain spots',
                          style: Theme.of(context).textTheme.bodySmall?.copyWith(
                                color: AppColors.muted,
                              ),
                        ),
                      ],
                    ),
                  ),
                  if (savedExperiences.isNotEmpty || savedPlaces.isNotEmpty)
                    InkWell(
                      borderRadius: BorderRadius.circular(AppRadius.pill),
                      onTap: () {
                        if (savedExperiences.isNotEmpty) {
                          final first = savedExperiences.first;
                          final regions = ref.read(regionsProvider).valueOrNull ?? const <Region>[];
                          final match = regions.where((r) => r.id == first.regionId).firstOrNull;
                          ref.read(planFormProvider.notifier).update((f) => f.copyWith(region: match, days: first.days));
                        }
                        context.push(Routes.plan);
                      },
                      child: Container(
                        padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 7),
                        decoration: BoxDecoration(
                          color: AppColors.forestGreen,
                          borderRadius: BorderRadius.circular(AppRadius.pill),
                        ),
                        child: Row(
                          mainAxisSize: MainAxisSize.min,
                          children: [
                            const Icon(Icons.alt_route_rounded, size: 15, color: AppColors.white),
                            const SizedBox(width: 4),
                            Text(
                              'Plan Itinerary',
                              style: Theme.of(context).textTheme.labelSmall?.copyWith(
                                    color: AppColors.white,
                                    fontWeight: FontWeight.w700,
                                  ),
                            ),
                          ],
                        ),
                      ),
                    ),
                ],
              ),
            ),

            AppSpacing.gapMd,

            // Segment Tabs
            Padding(
              padding: const EdgeInsets.symmetric(horizontal: AppSpacing.lg),
              child: Container(
                decoration: BoxDecoration(
                  color: AppColors.lightGrey,
                  borderRadius: BorderRadius.circular(AppRadius.pill),
                ),
                child: TabBar(
                  controller: _tabController,
                  indicatorSize: TabBarIndicatorSize.tab,
                  dividerColor: Colors.transparent,
                  indicator: BoxDecoration(
                    color: AppColors.forestGreen,
                    borderRadius: BorderRadius.circular(AppRadius.pill),
                    boxShadow: const [
                      BoxShadow(
                        color: AppColors.shadow,
                        blurRadius: 4,
                        offset: Offset(0, 2),
                      ),
                    ],
                  ),
                  labelColor: AppColors.white,
                  unselectedLabelColor: AppColors.muted,
                  labelStyle: const TextStyle(fontWeight: FontWeight.w700, fontSize: 13),
                  unselectedLabelStyle: const TextStyle(fontWeight: FontWeight.w500, fontSize: 13),
                  tabs: [
                    Tab(text: 'Expeditions (${savedExperiences.length})'),
                    Tab(text: 'Hidden Spots (${savedPlaces.length})'),
                  ],
                ),
              ),
            ),

            AppSpacing.gapMd,

            // Tab Views
            Expanded(
              child: TabBarView(
                controller: _tabController,
                children: [
                  // Tab 1: Expeditions
                  experiencesAsync.isLoading && savedExperiences.isEmpty && savedExperienceIds.isNotEmpty
                      ? const LoadingView(rows: 2, rowHeight: 180)
                      : savedExperiences.isEmpty
                      ? _EmptyWishlistView(
                          title: 'No Expeditions Saved Yet',
                          subtitle:
                              'Explore luxury itineraries across Swat, Hunza, Skardu, and Kumrat and tap the heart to save them here.',
                          ctaLabel: 'Browse Expeditions',
                          onCta: () => context.go(Routes.explore),
                          icon: Icons.landscape_outlined,
                        )
                      : ListView.separated(
                          padding: const EdgeInsets.fromLTRB(
                            AppSpacing.lg,
                            AppSpacing.xs,
                            AppSpacing.lg,
                            AppSizes.fabClearance + AppSpacing.lg,
                          ),
                          itemCount: savedExperiences.length,
                          separatorBuilder: (_, __) => AppSpacing.gapMd,
                          itemBuilder: (context, i) => Reveal(
                            index: i,
                            child: _SavedExperienceCard(item: savedExperiences[i]),
                          ),
                        ),

                  // Tab 2: Hidden Spots
                  placesAsync.isLoading && savedPlaces.isEmpty
                      ? const LoadingView(rows: 4)
                      : placesAsync.hasError && savedPlaces.isEmpty
                      ? ErrorView(message: errorMessage(placesAsync.error!), onRetry: () => ref.invalidate(wishlistProvider))
                      : savedPlaces.isEmpty
                      ? _EmptyWishlistView(
                          title: 'No Hidden Spots Saved',
                          subtitle:
                              'Discover secret alpine lakes, viewpoints, and pine trails verified by Unmapped travellers.',
                          ctaLabel: 'Find Hidden Spots',
                          onCta: () => context.push(Routes.search),
                          icon: Icons.explore_outlined,
                        )
                      : ListView.separated(
                          padding: const EdgeInsets.fromLTRB(
                            AppSpacing.lg,
                            AppSpacing.xs,
                            AppSpacing.lg,
                            AppSizes.fabClearance + AppSpacing.lg,
                          ),
                          itemCount: savedPlaces.length,
                          separatorBuilder: (_, __) => AppSpacing.gapMd,
                          itemBuilder: (context, i) => Reveal(
                            index: i,
                            child: _SavedPlaceRow(place: savedPlaces[i]),
                          ),
                        ),
                ],
              ),
            ),
          ],
        ),
      ),
    );
  }
}

class _SavedExperienceCard extends ConsumerWidget {
  const _SavedExperienceCard({required this.item});
  final ExperienceItem item;

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    return GestureDetector(
      onTap: () => context.push(Routes.experience(item.id)),
      child: Card(
        elevation: 0,
        shape: RoundedRectangleBorder(
          borderRadius: AppRadius.card,
          side: const BorderSide(color: AppColors.cardBorder, width: 1.2),
        ),
        clipBehavior: Clip.antiAlias,
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            // Image Banner
            SizedBox(
              height: 150,
              child: Stack(
                fit: StackFit.expand,
                children: [
                  Image.asset(
                    item.heroAsset,
                    fit: BoxFit.cover,
                    errorBuilder: (_, __, ___) => Container(
                      color: AppColors.forestGreenDark,
                      child: const Center(
                        child: Icon(Icons.landscape_rounded, size: 48, color: AppColors.white),
                      ),
                    ),
                  ),
                  Container(
                    decoration: const BoxDecoration(
                      gradient: LinearGradient(
                        begin: Alignment.topCenter,
                        end: Alignment.bottomCenter,
                        colors: [
                          Color(0x00000000),
                          Color(0x80000000),
                        ],
                      ),
                    ),
                  ),

                  // Category tag
                  Positioned(
                    top: AppSpacing.sm,
                    left: AppSpacing.sm,
                    child: Container(
                      padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 4),
                      decoration: BoxDecoration(
                        color: const Color(0x8C000000),
                        borderRadius: BorderRadius.circular(AppRadius.pill),
                      ),
                      child: Text(
                        '${item.location} • ${item.category}',
                        style: const TextStyle(
                          color: AppColors.white,
                          fontSize: 11,
                          fontWeight: FontWeight.w600,
                        ),
                      ),
                    ),
                  ),

                  // Remove / Heart button
                  Positioned(
                    top: AppSpacing.xs,
                    right: AppSpacing.xs,
                    child: IconButton(
                      icon: const Icon(Icons.favorite_rounded, color: AppColors.coral, size: 24),
                      tooltip: 'Remove from Wishlist',
                      onPressed: () {
                        final saved = ref.read(savedExperiencesProvider.notifier);
                        saved.toggle(item.id);
                        ScaffoldMessenger.of(context).showSnackBar(
                          SnackBar(
                            content: Text('Removed ${item.title} from wishlist.'),
                            behavior: SnackBarBehavior.floating,
                            action: SnackBarAction(
                              label: 'Undo',
                              textColor: AppColors.marigold,
                              onPressed: () => saved.toggle(item.id),
                            ),
                          ),
                        );
                      },
                    ),
                  ),

                  // Title on image
                  Positioned(
                    bottom: AppSpacing.sm,
                    left: AppSpacing.md,
                    right: AppSpacing.md,
                    child: Text(
                      item.title,
                      maxLines: 1,
                      overflow: TextOverflow.ellipsis,
                      style: AppTypography.serif(
                        size: 20,
                        weight: FontWeight.w700,
                        color: AppColors.white,
                      ),
                    ),
                  ),
                ],
              ),
            ),

            // Card details
            Padding(
              padding: const EdgeInsets.all(AppSpacing.md),
              child: Row(
                children: [
                  // Star rating
                  Row(
                    children: [
                      const Icon(Icons.star_rounded, size: 16, color: AppColors.marigold),
                      const SizedBox(width: 3),
                      Text(
                        '${item.rating}',
                        style: const TextStyle(fontWeight: FontWeight.w700, fontSize: 13),
                      ),
                      Text(
                        ' (${item.reviewsCount})',
                        style: const TextStyle(color: AppColors.muted, fontSize: 12),
                      ),
                    ],
                  ),

                  AppSpacing.gapSm,
                  Container(width: 4, height: 4, decoration: const BoxDecoration(color: AppColors.muted, shape: BoxShape.circle)),
                  AppSpacing.gapSm,

                  Text(
                    '${item.days} Days',
                    style: const TextStyle(fontWeight: FontWeight.w600, fontSize: 13, color: AppColors.ink),
                  ),

                  const Spacer(),

                  Column(
                    crossAxisAlignment: CrossAxisAlignment.end,
                    children: [
                      const Text(
                        'From',
                        style: TextStyle(fontSize: 10, color: AppColors.muted),
                      ),
                      Text(
                        'Rs ${item.pricePkr.toString().replaceAllMapped(RegExp(r'(\d{1,3})(?=(\d{3})+(?!\d))'), (m) => '${m[1]},')}',
                        style: const TextStyle(
                          fontSize: 15,
                          fontWeight: FontWeight.w800,
                          color: AppColors.forestGreen,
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
    );
  }
}

class _SavedPlaceRow extends ConsumerWidget {
  const _SavedPlaceRow({required this.place});
  final PlaceSummary place;

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    return GestureDetector(
      onTap: () => context.push(Routes.place(place.id)),
      child: Card(
        elevation: 0,
        shape: RoundedRectangleBorder(
          borderRadius: AppRadius.card,
          side: const BorderSide(color: AppColors.cardBorder, width: 1.2),
        ),
        clipBehavior: Clip.antiAlias,
        child: Row(
          children: [
            // Thumbnail
            SizedBox(
              width: 100,
              height: 100,
              child: Stack(
                fit: StackFit.expand,
                children: [
                  PlaceImage(url: place.thumbnail, category: place.category),
                  if (place.isHidden)
                    Positioned(
                      top: 4,
                      left: 4,
                      child: Container(
                        padding: const EdgeInsets.symmetric(horizontal: 5, vertical: 2),
                        decoration: BoxDecoration(
                          color: AppColors.marigold,
                          borderRadius: BorderRadius.circular(AppRadius.pill),
                        ),
                        child: const Text(
                          'Hidden',
                          style: TextStyle(
                            fontSize: 9,
                            fontWeight: FontWeight.w800,
                            color: AppColors.ink,
                          ),
                        ),
                      ),
                    ),
                ],
              ),
            ),

            AppSpacing.gapMd,

            // Details
            Expanded(
              child: Padding(
                padding: const EdgeInsets.symmetric(vertical: AppSpacing.sm),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(
                      place.name,
                      maxLines: 1,
                      overflow: TextOverflow.ellipsis,
                      style: AppTypography.serif(size: 16, color: AppColors.ink),
                    ),
                    AppSpacing.gapXs,
                    Row(
                      children: [
                        Text(
                          place.category.name,
                          style: const TextStyle(
                            fontSize: 12,
                            color: AppColors.muted,
                            fontWeight: FontWeight.w500,
                          ),
                        ),
                        if (place.credibility > 0) ...[
                          const SizedBox(width: 6),
                          Container(width: 3, height: 3, decoration: const BoxDecoration(color: AppColors.muted, shape: BoxShape.circle)),
                          const SizedBox(width: 6),
                          Text(
                            '${(place.credibility * 100).toInt()}% Verified',
                            style: const TextStyle(
                              fontSize: 11,
                              color: AppColors.forestGreen,
                              fontWeight: FontWeight.w700,
                            ),
                          ),
                        ],
                      ],
                    ),
                    AppSpacing.gapXs,
                    const Row(
                      children: [
                        Icon(Icons.arrow_forward_rounded, size: 14, color: AppColors.forestGreen),
                        SizedBox(width: 4),
                        Text(
                          'View Spot Details',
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
            ),

            // Remove IconButton
            IconButton(
              icon: const Icon(Icons.favorite_rounded, color: AppColors.coral, size: 22),
              tooltip: 'Remove',
              onPressed: () async {
                final wishlist = ref.read(wishlistProvider.notifier);
                final messenger = ScaffoldMessenger.of(context);
                try {
                  await wishlist.toggle(place);
                  messenger.showSnackBar(
                    SnackBar(
                      content: Text('Removed ${place.name} from wishlist.'),
                      behavior: SnackBarBehavior.floating,
                      action: SnackBarAction(
                        label: 'Undo',
                        textColor: AppColors.marigold,
                        onPressed: () => wishlist.toggle(place).ignore(),
                      ),
                    ),
                  );
                } on ApiException catch (e) {
                  messenger.showSnackBar(SnackBar(content: Text(e.message)));
                }
              },
            ),
          ],
        ),
      ),
    );
  }
}

class _EmptyWishlistView extends StatelessWidget {
  const _EmptyWishlistView({
    required this.title,
    required this.subtitle,
    required this.ctaLabel,
    required this.onCta,
    required this.icon,
  });

  final String title;
  final String subtitle;
  final String ctaLabel;
  final VoidCallback onCta;
  final IconData icon;

  @override
  Widget build(BuildContext context) {
    return Center(
      child: SingleChildScrollView(
        padding: const EdgeInsets.symmetric(horizontal: AppSpacing.xxl),
        child: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            Container(
              width: 80,
              height: 80,
              decoration: const BoxDecoration(
                color: Color(0x14FF6B4A),
                shape: BoxShape.circle,
              ),
              child: Icon(icon, size: 38, color: AppColors.coral),
            ),
            AppSpacing.gapMd,
            Text(
              title,
              style: AppTypography.serif(size: 22, color: AppColors.ink),
              textAlign: TextAlign.center,
            ),
            AppSpacing.gapSm,
            Text(
              subtitle,
              textAlign: TextAlign.center,
              style: Theme.of(context).textTheme.bodyMedium?.copyWith(
                    color: AppColors.muted,
                    height: 1.4,
                  ),
            ),
            AppSpacing.gapLg,
            ElevatedButton(
              style: ElevatedButton.styleFrom(
                backgroundColor: AppColors.forestGreen,
                foregroundColor: AppColors.white,
                shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(AppRadius.pill)),
                padding: const EdgeInsets.symmetric(horizontal: 24, vertical: 13),
              ),
              onPressed: onCta,
              child: Text(
                ctaLabel,
                style: const TextStyle(fontWeight: FontWeight.w700, fontSize: 14),
              ),
            ),
          ],
        ),
      ),
    );
  }
}
