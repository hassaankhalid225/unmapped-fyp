import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:share_plus/share_plus.dart';

import '../../../../core/router/route_names.dart';
import '../../../../core/theme/app_colors.dart';
import '../../../../core/theme/app_spacing.dart';
import '../../../../core/theme/app_typography.dart';
import '../../../../core/utils/formatters.dart';
import '../../../../core/widgets/badges.dart';
import '../../../../core/widgets/motion.dart';
import '../../../account/data/user_data.dart';
import '../../../trips/presentation/providers/trips_providers.dart';
import '../../data/experiences_data.dart';

class ExperienceDetailScreen extends ConsumerStatefulWidget {
  const ExperienceDetailScreen({super.key, required this.experienceId});
  final String experienceId;

  @override
  ConsumerState<ExperienceDetailScreen> createState() => _ExperienceDetailScreenState();
}

class _ExperienceDetailScreenState extends ConsumerState<ExperienceDetailScreen> {
  int _activeTab = 0; // 0: Overview, 1: Itinerary, 2: Inclusions, 3: Reviews
  bool _isDescriptionExpanded = false;

  static const _tabs = ['Overview', 'Itinerary', 'Inclusions', 'Reviews'];

  @override
  Widget build(BuildContext context) {
    final exp = ExperiencesData.byId(widget.experienceId);
    final isSaved = ref.watch(userDataProvider).ids(UserKeys.saved).contains(exp.id);
    final topInset = MediaQuery.paddingOf(context).top;

    return Scaffold(
      backgroundColor: AppColors.white,
      body: Stack(
        children: [
          // SCROLLABLE CONTENT
          SingleChildScrollView(
            padding: const EdgeInsets.only(bottom: 110),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                // HERO HEADER (Photo + Gradient + Title & Rating)
                SizedBox(
                  height: 380 + topInset,
                  child: Stack(
                    fit: StackFit.expand,
                    children: [
                      // High-res Scenic Mountain Image
                      Image.asset(
                        exp.heroAsset,
                        fit: BoxFit.cover,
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
                            stops: const [0.0, 0.4, 1.0],
                          ),
                        ),
                      ),

                      // Top Controls (Back, Heart, Share)
                      Positioned(
                        top: topInset + 10,
                        left: AppSpacing.lg,
                        right: AppSpacing.lg,
                        child: Row(
                          mainAxisAlignment: MainAxisAlignment.spaceBetween,
                          children: [
                            // Frosted Circular Back Button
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
                            // Frosted Heart & Share Buttons
                            Row(
                              children: [
                                Pressable(
                                  label: 'Save',
                                  onTap: () => ref.read(userDataProvider.notifier).toggle(UserKeys.saved, exp.id),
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
                                      text: 'Check out ${exp.title} in Pakistan on Unmapped! ${exp.days} days adventure: ${exp.subtitle}',
                                      subject: exp.title,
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

                      // Bottom Overlaid Title, Location, and Rating
                      Positioned(
                        left: AppSpacing.lg,
                        right: AppSpacing.lg,
                        bottom: 34,
                        child: Column(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: [
                            Text(
                              exp.title,
                              style: AppTypography.serif(
                                size: 32,
                                weight: FontWeight.w700,
                                color: AppColors.white,
                                letterSpacing: -0.6,
                              ),
                            ),
                            const SizedBox(height: 6),
                            Row(
                              children: [
                                const Icon(Icons.location_on_outlined, color: AppColors.white, size: 16),
                                const SizedBox(width: 4),
                                Text(
                                  '${exp.location} • ${exp.days} days • ${exp.nights} nights',
                                  style: AppTypography.sans(
                                    size: 13,
                                    weight: FontWeight.w500,
                                    color: AppColors.white.withValues(alpha: 0.9),
                                  ),
                                ),
                              ],
                            ),
                            const SizedBox(height: 8),
                            Row(
                              children: [
                                const Icon(Icons.star_rounded, color: AppColors.gold, size: 17),
                                const SizedBox(width: 4),
                                Text(
                                  '${exp.rating} (${exp.reviewsCount} reviews)',
                                  style: AppTypography.sans(
                                    size: 13,
                                    weight: FontWeight.w600,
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

                // WHITE CURVED BODY SHEET (Overlapping hero)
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

                        // TAB NAVIGATION (Overview, Itinerary, Inclusions, Reviews)
                        Padding(
                          padding: AppSpacing.screenPadding,
                          child: Row(
                            mainAxisAlignment: MainAxisAlignment.spaceBetween,
                            children: [
                              for (final (i, label) in _tabs.indexed)
                                Pressable(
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
                                        width: _activeTab == i ? 36 : 0,
                                        decoration: BoxDecoration(
                                          color: AppColors.forestGreen,
                                          borderRadius: BorderRadius.circular(999),
                                        ),
                                      ),
                                    ],
                                  ),
                                ),
                            ],
                          ),
                        ),

                        const Divider(height: 1, color: AppColors.line),
                        const SizedBox(height: 20),

                        // TAB CONTENT
                        Padding(
                          padding: AppSpacing.screenPadding,
                          child: switch (_activeTab) {
                            0 => _buildOverviewTab(exp),
                            1 => _buildItineraryTab(exp),
                            2 => _buildInclusionsTab(exp),
                            3 => _buildReviewsTab(exp),
                            _ => _buildOverviewTab(exp),
                          },
                        ),
                      ],
                    ),
                  ),
                ),
              ],
            ),
          ),

          // STICKY BOTTOM BOOKING BAR ($1,099/person | Book now ->)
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
                  mainAxisAlignment: MainAxisAlignment.spaceBetween,
                  children: [
                    // Price / person
                    Column(
                      mainAxisSize: MainAxisSize.min,
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        RichText(
                          text: TextSpan(
                            children: [
                              TextSpan(
                                text: Fmt.pkr(exp.pricePkr),
                                style: AppTypography.sans(
                                  size: 20,
                                  weight: FontWeight.w800,
                                  color: AppColors.ink,
                                ),
                              ),
                              TextSpan(
                                text: ' / person',
                                style: AppTypography.sans(
                                  size: 13,
                                  weight: FontWeight.w400,
                                  color: AppColors.muted,
                                ),
                              ),
                            ],
                          ),
                        ),
                        const SizedBox(height: 2),
                        Text(
                          'Estimated budget • All included',
                          style: AppTypography.sans(
                            size: 11,
                            weight: FontWeight.w500,
                            color: AppColors.forestGreen,
                          ),
                        ),
                      ],
                    ),

                    // Big Rounded Dark Forest-Green Button (Book now ->)
                    Pressable(
                      label: 'Book now',
                      onTap: () {
                        // Pre-populate planner with this destination
                        ref.read(planFormProvider.notifier).update((f) => f.copyWith(
                              days: exp.days,
                            ));
                        context.push(Routes.plan);
                      },
                      child: Container(
                        padding: const EdgeInsets.symmetric(horizontal: 24, vertical: 15),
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
                          mainAxisSize: MainAxisSize.min,
                          children: [
                            Text(
                              'Book now',
                              style: AppTypography.sans(
                                size: 15,
                                weight: FontWeight.w700,
                                color: AppColors.white,
                              ),
                            ),
                            const SizedBox(width: 8),
                            const Icon(
                              Icons.arrow_forward_rounded,
                              color: AppColors.white,
                              size: 18,
                            ),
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
      ),
    );
  }

  // OVERVIEW TAB (4 Feature Tiles, About this trip, Verified spots callout)
  Widget _buildOverviewTab(ExperienceItem exp) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        // 4 Highlight Feature Tiles (Resort stay, Breakfast, Transfers, Guide)
        Row(
          children: [
            _HighlightTile(
              icon: Icons.hotel_rounded,
              title: 'Resort stay',
              subtitle: '${exp.resortNights} nights',
            ),
            const SizedBox(width: 8),
            const _HighlightTile(
              icon: Icons.coffee_rounded,
              title: 'Breakfast',
              subtitle: 'Daily included',
            ),
            const SizedBox(width: 8),
            _HighlightTile(
              icon: Icons.directions_car_rounded,
              title: 'Transfers',
              subtitle: exp.transfers.split(' ').first,
            ),
            const SizedBox(width: 8),
            const _HighlightTile(
              icon: Icons.hiking_rounded,
              title: 'Guide',
              subtitle: 'Local Expert',
            ),
          ],
        ),

        const SizedBox(height: 24),

        // VERIFIED UNMAPPED HIDDEN SPOTS CALLOUT
        if (exp.isHiddenGem)
          Container(
            padding: const EdgeInsets.all(16),
            decoration: BoxDecoration(
              color: AppColors.tealMist,
              borderRadius: BorderRadius.circular(18),
              border: Border.all(color: AppColors.forestGreen.withValues(alpha: 0.2)),
            ),
            child: Row(
              children: [
                Container(
                  width: 44,
                  height: 44,
                  decoration: BoxDecoration(
                    color: AppColors.forestGreen,
                    borderRadius: BorderRadius.circular(12),
                  ),
                  child: const Icon(
                    Icons.explore_rounded,
                    color: AppColors.white,
                    size: 24,
                  ),
                ),
                const SizedBox(width: 14),
                Expanded(
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text(
                        'Verified Hidden Spots Included',
                        style: AppTypography.sans(
                          size: 14,
                          weight: FontWeight.w700,
                          color: AppColors.forestGreenDark,
                        ),
                      ),
                      const SizedBox(height: 3),
                      Text(
                        'Includes 2 secluded waterfalls and ridges verified from local scouts and community posts.',
                        style: AppTypography.sans(
                          size: 12,
                          weight: FontWeight.w400,
                          color: AppColors.forestGreenDark.withValues(alpha: 0.85),
                        ),
                      ),
                    ],
                  ),
                ),
              ],
            ),
          ),

        const SizedBox(height: 24),

        // "About this trip" SECTION
        Text(
          'About this trip',
          style: AppTypography.sans(
            size: 18,
            weight: FontWeight.w700,
            color: AppColors.ink,
          ),
        ),
        const SizedBox(height: 10),
        Text(
          exp.aboutText,
          maxLines: _isDescriptionExpanded ? null : 3,
          overflow: _isDescriptionExpanded ? null : TextOverflow.ellipsis,
          style: AppTypography.sans(
            size: 14,
            weight: FontWeight.w400,
            height: 1.6,
            color: AppColors.muted,
          ),
        ),
        const SizedBox(height: 6),
        Pressable(
          label: _isDescriptionExpanded ? 'Read less' : 'Read more',
          onTap: () => setState(() => _isDescriptionExpanded = !_isDescriptionExpanded),
          child: Row(
            mainAxisSize: MainAxisSize.min,
            children: [
              Text(
                _isDescriptionExpanded ? 'Read less' : 'Read more',
                style: AppTypography.sans(
                  size: 13,
                  weight: FontWeight.w600,
                  color: AppColors.forestGreen,
                ),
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

        const SizedBox(height: 24),

        // SAFETY & DIFFICULTY
        Row(
          children: [
            Expanded(
              child: Container(
                padding: const EdgeInsets.all(14),
                decoration: BoxDecoration(
                  color: AppColors.surfaceGrey,
                  borderRadius: BorderRadius.circular(14),
                ),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text('Safety Rating', style: AppTypography.sans(size: 12, color: AppColors.muted)),
                    const SizedBox(height: 4),
                    Text('Tier A (Verified Safe)', style: AppTypography.sans(size: 14, weight: FontWeight.w700, color: AppColors.forestGreen)),
                  ],
                ),
              ),
            ),
            const SizedBox(width: 10),
            Expanded(
              child: Container(
                padding: const EdgeInsets.all(14),
                decoration: BoxDecoration(
                  color: AppColors.surfaceGrey,
                  borderRadius: BorderRadius.circular(14),
                ),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text('Best Season', style: AppTypography.sans(size: 12, color: AppColors.muted)),
                    const SizedBox(height: 4),
                    Text('May — October', style: AppTypography.sans(size: 14, weight: FontWeight.w700, color: AppColors.ink)),
                  ],
                ),
              ),
            ),
          ],
        ),
      ],
    );
  }

  // ITINERARY TAB (Day-by-day plan)
  Widget _buildItineraryTab(ExperienceItem exp) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Text(
          '${exp.days} Days Detailed Schedule',
          style: AppTypography.sans(size: 18, weight: FontWeight.w700, color: AppColors.ink),
        ),
        const SizedBox(height: 14),
        for (final day in exp.itineraryDays) ...[
          Container(
            margin: const EdgeInsets.only(bottom: 18),
            padding: const EdgeInsets.all(16),
            decoration: BoxDecoration(
              color: AppColors.white,
              borderRadius: BorderRadius.circular(18),
              border: Border.all(color: AppColors.line),
              boxShadow: [
                BoxShadow(
                  color: Colors.black.withValues(alpha: 0.02),
                  blurRadius: 8,
                  offset: const Offset(0, 2),
                ),
              ],
            ),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Row(
                  children: [
                    Container(
                      padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 4),
                      decoration: BoxDecoration(
                        color: AppColors.forestGreen,
                        borderRadius: BorderRadius.circular(999),
                      ),
                      child: Text(
                        'Day ${day.dayNumber}',
                        style: AppTypography.sans(size: 12, weight: FontWeight.w700, color: AppColors.white),
                      ),
                    ),
                    const SizedBox(width: 10),
                    Expanded(
                      child: Text(
                        day.title,
                        style: AppTypography.sans(size: 15, weight: FontWeight.w700, color: AppColors.ink),
                      ),
                    ),
                  ],
                ),
                const SizedBox(height: 12),
                for (final stop in day.stops)
                  Padding(
                    padding: const EdgeInsets.symmetric(vertical: 6),
                    child: Row(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Text(
                          stop.time,
                          style: AppTypography.sans(size: 12, weight: FontWeight.w600, color: AppColors.forestGreen),
                        ),
                        const SizedBox(width: 12),
                        Expanded(
                          child: Column(
                            crossAxisAlignment: CrossAxisAlignment.start,
                            children: [
                              Row(
                                children: [
                                  Text(
                                    stop.title,
                                    style: AppTypography.sans(size: 14, weight: FontWeight.w600, color: AppColors.ink),
                                  ),
                                  if (stop.isHidden) ...[
                                    const SizedBox(width: 6),
                                    const HiddenBadge(compact: true),
                                  ],
                                ],
                              ),
                              const SizedBox(height: 2),
                              Text(
                                stop.description,
                                style: AppTypography.sans(size: 12, color: AppColors.muted),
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
        ],
      ],
    );
  }

  // INCLUSIONS TAB
  Widget _buildInclusionsTab(ExperienceItem exp) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Text('What is included', style: AppTypography.sans(size: 18, weight: FontWeight.w700, color: AppColors.ink)),
        const SizedBox(height: 12),
        for (final inc in exp.inclusions)
          Padding(
            padding: const EdgeInsets.symmetric(vertical: 6),
            child: Row(
              children: [
                const Icon(Icons.check_circle_rounded, color: AppColors.forestGreen, size: 20),
                const SizedBox(width: 12),
                Expanded(child: Text(inc, style: AppTypography.sans(size: 14, color: AppColors.ink))),
              ],
            ),
          ),
        const SizedBox(height: 20),
        Text('What is not included', style: AppTypography.sans(size: 18, weight: FontWeight.w700, color: AppColors.ink)),
        const SizedBox(height: 12),
        for (final exc in exp.exclusions)
          Padding(
            padding: const EdgeInsets.symmetric(vertical: 6),
            child: Row(
              children: [
                const Icon(Icons.cancel_rounded, color: AppColors.danger, size: 20),
                const SizedBox(width: 12),
                Expanded(child: Text(exc, style: AppTypography.sans(size: 14, color: AppColors.muted))),
              ],
            ),
          ),
      ],
    );
  }

  // REVIEWS TAB
  Widget _buildReviewsTab(ExperienceItem exp) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Row(
          children: [
            Text('${exp.rating}', style: AppTypography.sans(size: 38, weight: FontWeight.w800, color: AppColors.ink)),
            const SizedBox(width: 14),
            Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Row(
                  children: [
                    for (int i = 0; i < 5; i++)
                      const Icon(Icons.star_rounded, color: AppColors.gold, size: 20),
                  ],
                ),
                const SizedBox(height: 4),
                Text('Based on ${exp.reviewsCount} verified reviews', style: AppTypography.sans(size: 12, color: AppColors.muted)),
              ],
            ),
          ],
        ),
        const SizedBox(height: 20),
        const _ReviewItem(
          author: 'Hamza Farooq',
          date: '2 weeks ago',
          rating: 5,
          text: 'The secret ridge viewpoint was completely unbelievable! No tourists, crystal fresh air, and our jeep driver was super professional.',
        ),
        const SizedBox(height: 14),
        const _ReviewItem(
          author: 'Ayesha Malik',
          date: 'Last month',
          rating: 5,
          text: 'Best family trip we took to Swat. The app guided us away from highway traffic and the resort stay in Kalam was top notch.',
        ),
      ],
    );
  }
}

class _HighlightTile extends StatelessWidget {
  const _HighlightTile({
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
        padding: const EdgeInsets.symmetric(vertical: 12, horizontal: 8),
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
              style: AppTypography.sans(
                size: 11,
                weight: FontWeight.w700,
                color: AppColors.ink,
              ),
            ),
            const SizedBox(height: 2),
            Text(
              subtitle,
              maxLines: 1,
              overflow: TextOverflow.ellipsis,
              style: AppTypography.sans(
                size: 10,
                weight: FontWeight.w400,
                color: AppColors.muted,
              ),
            ),
          ],
        ),
      ),
    );
  }
}

class _ReviewItem extends StatelessWidget {
  const _ReviewItem({
    required this.author,
    required this.date,
    required this.rating,
    required this.text,
  });

  final String author;
  final String date;
  final int rating;
  final String text;

  @override
  Widget build(BuildContext context) {
    return Container(
      padding: const EdgeInsets.all(14),
      decoration: BoxDecoration(
        color: AppColors.surfaceGrey,
        borderRadius: BorderRadius.circular(16),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            mainAxisAlignment: MainAxisAlignment.spaceBetween,
            children: [
              Text(author, style: AppTypography.sans(size: 14, weight: FontWeight.w700, color: AppColors.ink)),
              Text(date, style: AppTypography.sans(size: 12, color: AppColors.muted)),
            ],
          ),
          const SizedBox(height: 4),
          Row(
            children: [
              for (int i = 0; i < rating; i++)
                const Icon(Icons.star_rounded, color: AppColors.gold, size: 15),
            ],
          ),
          const SizedBox(height: 6),
          Text(text, style: AppTypography.sans(size: 13, height: 1.4, color: AppColors.ink)),
        ],
      ),
    );
  }
}
