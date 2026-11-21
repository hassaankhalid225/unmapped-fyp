import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../../../../core/router/route_names.dart';
import '../../../../core/theme/app_colors.dart';
import '../../../../core/theme/app_spacing.dart';
import '../../../../core/theme/app_typography.dart';
import '../../../../core/utils/formatters.dart';
import '../../../../core/widgets/motion.dart';
import '../../../../core/constants/app_strings.dart';
import '../../../../core/widgets/state_views.dart';
import '../../../../shared/models/region.dart';
import '../../../places/presentation/providers/places_providers.dart';
import '../../data/experiences_repository.dart';
import '../providers/experiences_providers.dart';

class ExploreScreen extends ConsumerStatefulWidget {
  const ExploreScreen({super.key});

  @override
  ConsumerState<ExploreScreen> createState() => _ExploreScreenState();
}

class _ExploreScreenState extends ConsumerState<ExploreScreen> {
  String _selectedCategory = 'All';
  String _selectedRegion = 'All';
  int _maxBudget = 120000;
  int _selectedDuration = 0; // 0: All, 1: 1-3d, 2: 4-5d, 3: 6+d

  static const _categories = [
    'All',
    'Mountains',
    'Valleys',
    'Hidden Gems',
    'Adventure',
    'Lakes',
  ];

  /// 'All' plus the short name of every region from GET /regions.
  List<String> get _regions => [
        'All',
        for (final r in ref.read(regionsProvider).valueOrNull ?? const <Region>[]) r.shortName,
      ];

  bool get _hasActiveFilters =>
      _selectedRegion != 'All' || _maxBudget < 120000 || _selectedDuration > 0;

  void _showFilterSheet(BuildContext context) {
    showModalBottomSheet<void>(
      context: context,
      backgroundColor: Colors.transparent,
      isScrollControlled: true,
      builder: (sheetContext) {
        return StatefulBuilder(
          builder: (ctx, setSheetState) {
            return Container(
              padding: EdgeInsets.only(
                top: 16,
                left: 20,
                right: 20,
                bottom: MediaQuery.paddingOf(ctx).bottom + 20,
              ),
              decoration: const BoxDecoration(
                color: AppColors.white,
                borderRadius: BorderRadius.vertical(top: Radius.circular(28)),
              ),
              child: Column(
                mainAxisSize: MainAxisSize.min,
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Center(
                    child: Container(
                      width: 40,
                      height: 4,
                      decoration: BoxDecoration(
                        color: AppColors.line,
                        borderRadius: BorderRadius.circular(2),
                      ),
                    ),
                  ),
                  const SizedBox(height: 18),
                  Row(
                    mainAxisAlignment: MainAxisAlignment.spaceBetween,
                    children: [
                      Text(
                        'Filter Expeditions',
                        style: AppTypography.serif(
                          size: 22,
                          weight: FontWeight.w700,
                          color: AppColors.ink,
                        ),
                      ),
                      TextButton(
                        onPressed: () {
                          setSheetState(() {
                            _selectedRegion = 'All';
                            _maxBudget = 120000;
                            _selectedDuration = 0;
                          });
                          setState(() {});
                        },
                        child: Text(
                          'Reset',
                          style: AppTypography.sans(
                            size: 13,
                            weight: FontWeight.w600,
                            color: AppColors.forestGreen,
                          ),
                        ),
                      ),
                    ],
                  ),
                  const SizedBox(height: 16),
                  Text('Region / Valley', style: AppTypography.sans(size: 14, weight: FontWeight.w700, color: AppColors.ink)),
                  const SizedBox(height: 8),
                  Wrap(
                    spacing: 8,
                    runSpacing: 8,
                    children: [
                      for (final r in _regions)
                        ChoiceChip(
                          label: Text(r),
                          selected: _selectedRegion == r,
                          selectedColor: AppColors.forestGreen,
                          labelStyle: TextStyle(
                            color: _selectedRegion == r ? Colors.white : AppColors.ink,
                            fontWeight: FontWeight.w600,
                            fontSize: 12,
                          ),
                          onSelected: (_) => setSheetState(() => _selectedRegion = r),
                        ),
                    ],
                  ),
                  const SizedBox(height: 18),
                  Text('Duration', style: AppTypography.sans(size: 14, weight: FontWeight.w700, color: AppColors.ink)),
                  const SizedBox(height: 8),
                  Row(
                    children: [
                      _durationChip(ctx, setSheetState, 'Any', 0),
                      const SizedBox(width: 8),
                      _durationChip(ctx, setSheetState, '1-3 Days', 1),
                      const SizedBox(width: 8),
                      _durationChip(ctx, setSheetState, '4-5 Days', 2),
                      const SizedBox(width: 8),
                      _durationChip(ctx, setSheetState, '6+ Days', 3),
                    ],
                  ),
                  const SizedBox(height: 18),
                  Row(
                    mainAxisAlignment: MainAxisAlignment.spaceBetween,
                    children: [
                      Text('Max Budget (PKR)', style: AppTypography.sans(size: 14, weight: FontWeight.w700, color: AppColors.ink)),
                      Text(Fmt.pkr(_maxBudget), style: AppTypography.sans(size: 14, weight: FontWeight.w700, color: AppColors.forestGreen)),
                    ],
                  ),
                  Slider(
                    value: _maxBudget.toDouble(),
                    min: 15000,
                    max: 120000,
                    divisions: 7,
                    activeColor: AppColors.forestGreen,
                    onChanged: (v) => setSheetState(() => _maxBudget = v.toInt()),
                  ),
                  const SizedBox(height: 16),
                  SizedBox(
                    width: double.infinity,
                    child: ElevatedButton(
                      style: ElevatedButton.styleFrom(
                        backgroundColor: AppColors.forestGreen,
                        padding: const EdgeInsets.symmetric(vertical: 14),
                        shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(999)),
                      ),
                      onPressed: () {
                        setState(() {});
                        Navigator.pop(sheetContext);
                      },
                      child: Text(
                        'Apply Filters',
                        style: AppTypography.sans(
                          size: 15,
                          weight: FontWeight.w700,
                          color: AppColors.white,
                        ),
                      ),
                    ),
                  ),
                ],
              ),
            );
          },
        );
      },
    );
  }

  Widget _durationChip(BuildContext context, StateSetter setSheetState, String label, int value) {
    final isSelected = _selectedDuration == value;
    return Expanded(
      child: GestureDetector(
        onTap: () => setSheetState(() => _selectedDuration = value),
        child: Container(
          padding: const EdgeInsets.symmetric(vertical: 8),
          decoration: BoxDecoration(
            color: isSelected ? AppColors.forestGreen : AppColors.surfaceGrey,
            borderRadius: BorderRadius.circular(10),
            border: Border.all(color: isSelected ? AppColors.forestGreen : AppColors.cardBorder),
          ),
          alignment: Alignment.center,
          child: Text(
            label,
            style: TextStyle(
              fontSize: 11,
              fontWeight: FontWeight.w600,
              color: isSelected ? Colors.white : AppColors.ink,
            ),
          ),
        ),
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    final topInset = MediaQuery.paddingOf(context).top;
    final async = ref.watch(experiencesProvider);
    ref.watch(regionsProvider);
    final allExperiences = async.valueOrNull ?? const <ExperienceItem>[];
    final featured = allExperiences.where((e) => e.isRecommended).firstOrNull ?? allExperiences.firstOrNull;

    final filtered = allExperiences.where((e) {
      if (_selectedCategory != 'All' && e.category.toLowerCase() != _selectedCategory.toLowerCase()) {
        return false;
      }
      if (_selectedRegion != 'All' && !e.location.toLowerCase().contains(_selectedRegion.toLowerCase())) {
        return false;
      }
      if (e.pricePkr > _maxBudget) {
        return false;
      }
      if (_selectedDuration == 1 && e.days > 3) return false;
      if (_selectedDuration == 2 && (e.days < 4 || e.days > 5)) return false;
      if (_selectedDuration == 3 && e.days < 6) return false;
      return true;
    }).toList();

    return Scaffold(
      backgroundColor: AppColors.snow,
      body: SingleChildScrollView(
        padding: const EdgeInsets.only(bottom: AppSizes.navClearance),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            SizedBox(height: topInset + 12),

            // TOP SEARCH BAR (Search destinations, tours... + Filter icon)
            Padding(
              padding: AppSpacing.screenPadding,
              child: Row(
                children: [
                  Expanded(
                    child: Pressable(
                      label: 'Search destinations, tours...',
                      onTap: () => context.push(Routes.search),
                      child: Container(
                        height: 52,
                        padding: const EdgeInsets.symmetric(horizontal: 16),
                        decoration: BoxDecoration(
                          color: AppColors.white,
                          borderRadius: BorderRadius.circular(999),
                          border: Border.all(color: AppColors.line),
                          boxShadow: [
                            BoxShadow(
                              color: Colors.black.withValues(alpha: 0.04),
                              blurRadius: 10,
                              offset: const Offset(0, 3),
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
                            const SizedBox(width: 10),
                            Text(
                              'Search destinations, tours...',
                              style: AppTypography.sans(
                                size: 14,
                                weight: FontWeight.w400,
                                color: AppColors.muted,
                              ),
                            ),
                          ],
                        ),
                      ),
                    ),
                  ),
                  const SizedBox(width: 10),
                  // Filter Button
                  Pressable(
                    label: 'Filter',
                    onTap: () => _showFilterSheet(context),
                    child: Container(
                      width: 52,
                      height: 52,
                      decoration: BoxDecoration(
                        color: _hasActiveFilters ? AppColors.forestGreen : AppColors.white,
                        shape: BoxShape.circle,
                        border: Border.all(color: _hasActiveFilters ? AppColors.forestGreen : AppColors.line),
                        boxShadow: [
                          BoxShadow(
                            color: Colors.black.withValues(alpha: 0.04),
                            blurRadius: 10,
                            offset: const Offset(0, 3),
                          ),
                        ],
                      ),
                      child: Stack(
                        alignment: Alignment.center,
                        children: [
                          Icon(
                            Icons.tune_rounded,
                            color: _hasActiveFilters ? AppColors.white : AppColors.ink,
                            size: 20,
                          ),
                          if (_hasActiveFilters)
                            Positioned(
                              top: 13,
                              right: 13,
                              child: Container(
                                width: 8,
                                height: 8,
                                decoration: const BoxDecoration(
                                  color: AppColors.marigold,
                                  shape: BoxShape.circle,
                                ),
                              ),
                            ),
                        ],
                      ),
                    ),
                  ),
                ],
              ),
            ),

            const SizedBox(height: 18),

            // HORIZONTAL CATEGORY FILTER PILLS
            SizedBox(
              height: 38,
              child: ListView.separated(
                scrollDirection: Axis.horizontal,
                padding: AppSpacing.screenPadding,
                itemCount: _categories.length,
                separatorBuilder: (_, __) => const SizedBox(width: 8),
                itemBuilder: (context, index) {
                  final cat = _categories[index];
                  final isSelected = cat == _selectedCategory;
                  return Pressable(
                    label: cat,
                    onTap: () => setState(() => _selectedCategory = cat),
                    child: AnimatedContainer(
                      duration: const Duration(milliseconds: 200),
                      padding: const EdgeInsets.symmetric(horizontal: 18, vertical: 8),
                      decoration: BoxDecoration(
                        color: isSelected ? AppColors.forestGreen : AppColors.white,
                        borderRadius: BorderRadius.circular(999),
                        border: Border.all(
                          color: isSelected ? AppColors.forestGreen : AppColors.line,
                        ),
                      ),
                      child: Center(
                        child: Text(
                          cat,
                          style: AppTypography.sans(
                            size: 13,
                            weight: isSelected ? FontWeight.w600 : FontWeight.w500,
                            color: isSelected ? AppColors.white : AppColors.ink,
                          ),
                        ),
                      ),
                    ),
                  );
                },
              ),
            ),

            const SizedBox(height: 20),

            // LARGE FEATURED DESTINATION CARD ("Recommended")
            if (featured != null)
              Padding(
                padding: AppSpacing.screenPadding,
                child: _FeaturedHeroCard(experience: featured),
              ),
            if (async.isLoading && allExperiences.isEmpty) const LoadingView(rows: 3, rowHeight: 110),
            if (async.hasError && allExperiences.isEmpty)
              ErrorView(message: errorMessage(async.error!), onRetry: () => ref.invalidate(experiencesProvider)),
            if (async.hasValue && filtered.isEmpty)
              const EmptyView(message: AppStrings.noExperiences, icon: Icons.landscape_outlined),

            const SizedBox(height: 26),

            // SECTION: BEST EXPERIENCES FOR YOU
            Padding(
              padding: AppSpacing.screenPadding,
              child: Row(
                mainAxisAlignment: MainAxisAlignment.spaceBetween,
                children: [
                  Text(
                    'Best experiences for you',
                    style: AppTypography.sans(
                      size: 20,
                      weight: FontWeight.w700,
                      color: AppColors.ink,
                      letterSpacing: -0.3,
                    ),
                  ),
                  Pressable(
                    label: 'View all',
                    onTap: () => setState(() {
                      _selectedCategory = 'All';
                      _selectedRegion = 'All';
                      _maxBudget = 120000;
                      _selectedDuration = 0;
                    }),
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

            const SizedBox(height: 14),

            // EXPERIENCES LIST (Horizontal Image Card Layout)
            Padding(
              padding: AppSpacing.screenPadding,
              child: ListView.separated(
                shrinkWrap: true,
                physics: const NeverScrollableScrollPhysics(),
                itemCount: filtered.length,
                separatorBuilder: (_, __) => const SizedBox(height: 12),
                itemBuilder: (context, index) {
                  final exp = filtered[index];
                  return Reveal(
                    index: 2 + index,
                    child: _ExperienceRowCard(experience: exp),
                  );
                },
              ),
            ),
          ],
        ),
      ),
      floatingActionButtonLocation: FloatingActionButtonLocation.endFloat,
      floatingActionButton: Padding(
        padding: const EdgeInsets.only(bottom: AppSizes.navClearance - 8),
        child: FloatingActionButton.extended(
          backgroundColor: AppColors.forestGreenDark,
          elevation: 4,
          icon: const Icon(Icons.map_rounded, color: AppColors.marigold, size: 20),
          label: Text(
            'Explore Map',
            style: AppTypography.sans(
              size: 13,
              weight: FontWeight.w700,
              color: AppColors.white,
            ),
          ),
          onPressed: () => context.push(Routes.map),
        ),
      ),
    );
  }
}

class _FeaturedHeroCard extends ConsumerWidget {
  const _FeaturedHeroCard({required this.experience});
  final ExperienceItem experience;

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final isSaved = ref.watch(savedExperiencesProvider).contains(experience.id);

    return Pressable(
      label: experience.title,
      onTap: () => context.push(Routes.experience(experience.id)),
      child: Container(
        height: 285,
        decoration: BoxDecoration(
          borderRadius: BorderRadius.circular(24),
          boxShadow: [
            BoxShadow(
              color: Colors.black.withValues(alpha: 0.12),
              blurRadius: 18,
              offset: const Offset(0, 8),
            ),
          ],
        ),
        child: ClipRRect(
          borderRadius: BorderRadius.circular(24),
          child: Stack(
            fit: StackFit.expand,
            children: [
              // Photo
              Image.asset(
                experience.heroAsset,
                fit: BoxFit.cover,
              ),

              // Gradient Scrim
              DecoratedBox(
                decoration: BoxDecoration(
                  gradient: LinearGradient(
                    begin: Alignment.topCenter,
                    end: Alignment.bottomCenter,
                    colors: [
                      Colors.black.withValues(alpha: 0.35),
                      Colors.transparent,
                      Colors.black.withValues(alpha: 0.85),
                    ],
                    stops: const [0.0, 0.45, 1.0],
                  ),
                ),
              ),

              // Top Badges: "Recommended" + Heart Bookmark
              Positioned(
                top: 16,
                left: 16,
                right: 16,
                child: Row(
                  mainAxisAlignment: MainAxisAlignment.spaceBetween,
                  children: [
                    Container(
                      padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 6),
                      decoration: BoxDecoration(
                        color: Colors.black.withValues(alpha: 0.35),
                        borderRadius: BorderRadius.circular(999),
                        border: Border.all(color: Colors.white.withValues(alpha: 0.3)),
                      ),
                      child: Row(
                        mainAxisSize: MainAxisSize.min,
                        children: [
                          const Text('🌿', style: TextStyle(fontSize: 13)),
                          const SizedBox(width: 5),
                          Text(
                            'Recommended',
                            style: AppTypography.sans(
                              size: 12,
                              weight: FontWeight.w600,
                              color: AppColors.white,
                            ),
                          ),
                        ],
                      ),
                    ),
                    Pressable(
                      label: 'Save',
                      onTap: () {
                        final nowSaved = !isSaved;
                        ref.read(savedExperiencesProvider.notifier).toggle(experience.id);
                        ScaffoldMessenger.of(context).hideCurrentSnackBar();
                        ScaffoldMessenger.of(context).showSnackBar(
                          SnackBar(
                            backgroundColor: AppColors.forestGreenDark,
                            behavior: SnackBarBehavior.floating,
                            shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(12)),
                            content: Text(nowSaved ? 'Saved ${experience.title} to Wishlist' : 'Removed from Wishlist'),
                          ),
                        );
                      },
                      child: Container(
                        width: 38,
                        height: 38,
                        decoration: BoxDecoration(
                          color: Colors.black.withValues(alpha: 0.35),
                          shape: BoxShape.circle,
                          border: Border.all(color: Colors.white.withValues(alpha: 0.3)),
                        ),
                        child: Icon(
                          isSaved ? Icons.favorite_rounded : Icons.favorite_border_rounded,
                          color: isSaved ? AppColors.danger : AppColors.white,
                          size: 19,
                        ),
                      ),
                    ),
                  ],
                ),
              ),

              // Bottom Info: Title, Subtitle, Meta Row (Rating, Days, Price)
              Positioned(
                left: 18,
                right: 18,
                bottom: 18,
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(
                      '${experience.location} 🇵🇰',
                      style: AppTypography.serif(
                        size: 26,
                        weight: FontWeight.w700,
                        color: AppColors.white,
                        letterSpacing: -0.5,
                      ),
                    ),
                    const SizedBox(height: 4),
                    Text(
                      experience.subtitle,
                      style: AppTypography.sans(
                        size: 13,
                        weight: FontWeight.w400,
                        color: AppColors.white.withValues(alpha: 0.9),
                      ),
                    ),
                    const SizedBox(height: 12),
                    Row(
                      children: [
                        const Icon(Icons.star_rounded, color: AppColors.gold, size: 16),
                        const SizedBox(width: 4),
                        Text(
                          '${experience.rating} (${experience.reviewsCount})',
                          style: AppTypography.sans(
                            size: 12,
                            weight: FontWeight.w600,
                            color: AppColors.white,
                          ),
                        ),
                        const SizedBox(width: 14),
                        const Icon(Icons.schedule_rounded, color: AppColors.white, size: 15),
                        const SizedBox(width: 4),
                        Text(
                          '${experience.days} days',
                          style: AppTypography.sans(
                            size: 12,
                            weight: FontWeight.w600,
                            color: AppColors.white,
                          ),
                        ),
                        const Spacer(),
                        Text(
                          'From ${Fmt.pkr(experience.pricePkr)}',
                          style: AppTypography.sans(
                            size: 14,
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

class _ExperienceRowCard extends ConsumerWidget {
  const _ExperienceRowCard({required this.experience});
  final ExperienceItem experience;

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final isSaved = ref.watch(savedExperiencesProvider).contains(experience.id);

    return Pressable(
      label: experience.title,
      onTap: () => context.push(Routes.experience(experience.id)),
      child: Container(
        padding: const EdgeInsets.all(10),
        decoration: BoxDecoration(
          color: AppColors.white,
          borderRadius: BorderRadius.circular(18),
          border: Border.all(color: AppColors.cardBorder),
          boxShadow: [
            BoxShadow(
              color: Colors.black.withValues(alpha: 0.03),
              blurRadius: 10,
              offset: const Offset(0, 3),
            ),
          ],
        ),
        child: Row(
          children: [
            // Left Thumbnail
            ClipRRect(
              borderRadius: BorderRadius.circular(14),
              child: SizedBox(
                width: 76,
                height: 76,
                child: Image.asset(
                  experience.heroAsset,
                  fit: BoxFit.cover,
                ),
              ),
            ),
            const SizedBox(width: 14),

            // Middle Content: Title, Category & Days, Price
            Expanded(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(
                    experience.title,
                    maxLines: 1,
                    overflow: TextOverflow.ellipsis,
                    style: AppTypography.sans(
                      size: 15,
                      weight: FontWeight.w700,
                      color: AppColors.ink,
                    ),
                  ),
                  const SizedBox(height: 3),
                  Text(
                    '${experience.days} days • ${experience.category}',
                    style: AppTypography.sans(
                      size: 12,
                      weight: FontWeight.w400,
                      color: AppColors.muted,
                    ),
                  ),
                  const SizedBox(height: 6),
                  Text(
                    Fmt.pkr(experience.pricePkr),
                    style: AppTypography.sans(
                      size: 14,
                      weight: FontWeight.w700,
                      color: AppColors.forestGreen,
                    ),
                  ),
                ],
              ),
            ),

            // Right Meta: Rating and Options
            Column(
              crossAxisAlignment: CrossAxisAlignment.end,
              children: [
                GestureDetector(
                  onTap: () {
                    final nowSaved = !isSaved;
                    ref.read(savedExperiencesProvider.notifier).toggle(experience.id);
                    ScaffoldMessenger.of(context).hideCurrentSnackBar();
                    ScaffoldMessenger.of(context).showSnackBar(
                      SnackBar(
                        backgroundColor: AppColors.forestGreenDark,
                        behavior: SnackBarBehavior.floating,
                        shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(12)),
                        content: Text(nowSaved ? 'Saved ${experience.title} to Wishlist' : 'Removed from Wishlist'),
                      ),
                    );
                  },
                  child: Icon(
                    isSaved ? Icons.favorite_rounded : Icons.favorite_border_rounded,
                    color: isSaved ? AppColors.danger : AppColors.muted,
                    size: 20,
                  ),
                ),
                const SizedBox(height: 18),
                Row(
                  mainAxisSize: MainAxisSize.min,
                  children: [
                    const Icon(Icons.star_rounded, color: AppColors.gold, size: 16),
                    const SizedBox(width: 3),
                    Text(
                      experience.rating.toStringAsFixed(1),
                      style: AppTypography.sans(
                        size: 13,
                        weight: FontWeight.w700,
                        color: AppColors.ink,
                      ),
                    ),
                  ],
                ),
              ],
            ),
          ],
        ),
      ),
    );
  }
}

