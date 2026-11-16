import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../../../../core/router/route_names.dart';
import '../../../../core/theme/app_colors.dart';
import '../../../../core/theme/app_spacing.dart';
import '../../../../core/theme/app_typography.dart';
import '../../../../core/utils/formatters.dart';
import '../../../../core/widgets/motion.dart';
import '../../../account/data/user_data.dart';
import '../../data/experiences_data.dart';

class ExploreScreen extends ConsumerStatefulWidget {
  const ExploreScreen({super.key});

  @override
  ConsumerState<ExploreScreen> createState() => _ExploreScreenState();
}

class _ExploreScreenState extends ConsumerState<ExploreScreen> {
  String _selectedCategory = 'All';

  static const _categories = [
    'All',
    'Mountains',
    'Valleys',
    'Hidden Gems',
    'Adventure',
    'Lakes',
  ];

  @override
  Widget build(BuildContext context) {
    final topInset = MediaQuery.paddingOf(context).top;
    const allExperiences = ExperiencesData.all;
    final featured = allExperiences.firstWhere((e) => e.isRecommended, orElse: () => allExperiences.first);

    final filtered = _selectedCategory == 'All'
        ? allExperiences
        : allExperiences.where((e) => e.category.toLowerCase() == _selectedCategory.toLowerCase()).toList();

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
                    onTap: () => context.push(Routes.search),
                    child: Container(
                      width: 52,
                      height: 52,
                      decoration: BoxDecoration(
                        color: AppColors.white,
                        shape: BoxShape.circle,
                        border: Border.all(color: AppColors.line),
                        boxShadow: [
                          BoxShadow(
                            color: Colors.black.withValues(alpha: 0.04),
                            blurRadius: 10,
                            offset: const Offset(0, 3),
                          ),
                        ],
                      ),
                      child: const Icon(
                        Icons.tune_rounded,
                        color: AppColors.ink,
                        size: 20,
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
            Padding(
              padding: AppSpacing.screenPadding,
              child: _FeaturedHeroCard(experience: featured),
            ),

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
                    onTap: () => context.push(Routes.pickDestination),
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
    );
  }
}

class _FeaturedHeroCard extends ConsumerWidget {
  const _FeaturedHeroCard({required this.experience});
  final ExperienceItem experience;

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final isSaved = ref.watch(userDataProvider).ids(UserKeys.saved).contains(experience.id);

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
                      onTap: () => ref.read(userDataProvider.notifier).toggle(UserKeys.saved, experience.id),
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
                          '${experience.rating} (${(experience.reviewsCount / 1000).toStringAsFixed(1)}k)',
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

class _ExperienceRowCard extends StatelessWidget {
  const _ExperienceRowCard({required this.experience});
  final ExperienceItem experience;

  @override
  Widget build(BuildContext context) {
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
                const Icon(
                  Icons.more_horiz_rounded,
                  color: AppColors.muted,
                  size: 20,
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
