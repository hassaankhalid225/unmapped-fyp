import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../../../../core/constants/app_strings.dart';
import '../../../../core/router/route_names.dart';
import '../../../../core/theme/app_colors.dart';
import '../../../../core/theme/app_spacing.dart';
import '../../../../core/utils/formatters.dart';
import '../../../../core/utils/maps_launcher.dart';
import '../../../account/data/user_data.dart';
import '../../../../core/widgets/badges.dart';
import '../../../../core/widgets/controls.dart';
import '../../../../core/widgets/motion.dart';
import '../../../../core/widgets/place_image.dart';
import '../../../../core/widgets/primary_button.dart';
import '../../../../shared/models/place.dart';
import '../providers/places_providers.dart';

class PlaceDetailScreen extends ConsumerWidget {
  const PlaceDetailScreen({super.key, required this.placeId});
  final String placeId;

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    return Scaffold(body: _Body(place: ref.watch(placeDetailProvider(placeId))));
  }
}

class _Body extends ConsumerStatefulWidget {
  const _Body({required this.place});
  final PlaceDetail place;

  @override
  ConsumerState<_Body> createState() => _BodyState();
}

class _BodyState extends ConsumerState<_Body> {
  static const _bottomBarClearance = 100.0;

  void _checkIn() {
    ref.read(userDataProvider.notifier).addId(UserKeys.visited, widget.place.id);
    context.push<void>(Routes.review(widget.place.id, widget.place.name));
  }

  Widget _link(String label, IconData icon, VoidCallback onTap) => Pressable(
        label: label,
        onTap: onTap,
        child: Container(
          padding: const EdgeInsets.all(AppSpacing.md - 2),
          decoration: BoxDecoration(color: AppColors.white, borderRadius: AppRadius.card),
          child: Row(
            children: [
              Icon(icon, color: AppColors.teal),
              AppSpacing.gapSm,
              Expanded(child: Text(label, style: Theme.of(context).textTheme.titleMedium)),
              const Icon(Icons.chevron_right_rounded, color: AppColors.muted),
            ],
          ),
        ),
      );

  Future<void> _navigate() => openDirections(widget.place.latLng);

  @override
  Widget build(BuildContext context) {
    final p = widget.place;
    final text = Theme.of(context).textTheme;
    final top = MediaQuery.paddingOf(context).top;
    final isSaved = ref.watch(userDataProvider).ids(UserKeys.saved).contains(p.id);

    Widget fact(String value, String label) => Expanded(
          child: Container(
            padding: const EdgeInsets.all(AppSpacing.sm),
            decoration: BoxDecoration(color: AppColors.white, borderRadius: BorderRadius.circular(AppRadius.md)),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [Text(value, style: text.titleLarge), Text(label, style: text.bodySmall)],
            ),
          ),
        );

    return Stack(
      children: [
        ListView(
          padding: const EdgeInsets.only(bottom: _bottomBarClearance),
          children: [
            SizedBox(
              height: AppSizes.placeHeader,
              child: Stack(
                fit: StackFit.expand,
                children: [
                  PlaceImage(url: p.photos.isNotEmpty ? p.photos.first : p.thumbnail, category: p.category),
                  Positioned(
                    left: 0,
                    right: 0,
                    bottom: 0,
                    height: AppSizes.sheetOverlap,
                    child: DecoratedBox(decoration: sheetDecoration()),
                  ),
                ],
              ),
            ),
            Padding(
              padding: AppSpacing.screenPadding,
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Reveal(
                    child: Wrap(
                      spacing: AppSpacing.xs,
                      runSpacing: AppSpacing.xs,
                      crossAxisAlignment: WrapCrossAlignment.center,
                      children: [
                        if (p.isHidden) const HiddenBadge(),
                        TagLabel(text: AppStrings.safety(p.safetyTier)),
                        Text(AppStrings.sureReal(Fmt.percent(p.credibility)), style: text.bodySmall),
                      ],
                    ),
                  ),
                  AppSpacing.gapXs,
                  Reveal(index: 1, child: Text(p.name, style: text.displaySmall)),
                  if (p.nameUr != null)
                    Text(p.nameUr!, style: text.titleMedium?.copyWith(color: AppColors.muted), textDirection: TextDirection.rtl),
                  if (p.ratingAvg != null) ...[
                    AppSpacing.gapXs,
                    InfoChip(icon: Icons.star_rounded, label: '${p.ratingAvg!.toStringAsFixed(1)} (${p.ratingCount})'),
                  ],
                  if (p.description != null) ...[
                    AppSpacing.gapSm,
                    Reveal(index: 2, child: Text(p.description!, style: text.bodyLarge)),
                  ],
                  AppSpacing.gapMd,
                  Reveal(
                    index: 3,
                    child: Text(
                      p.bestMonths.isEmpty ? AppStrings.bestMonthsAll : AppStrings.bestMonths,
                      style: text.headlineSmall,
                    ),
                  ),
                  AppSpacing.gapXs,
                  Reveal(index: 4, child: _MonthStrip(months: p.bestMonths)),
                  AppSpacing.gapMd,
                  Reveal(
                    index: 5,
                    child: Row(
                      children: [
                        fact(AppStrings.outOfFive(p.accessDifficulty), AppStrings.access),
                        AppSpacing.gapXs,
                        fact(Fmt.duration(p.visitDurationMin * 60), AppStrings.visitTime),
                        AppSpacing.gapXs,
                        fact(p.entryFeePkr == 0 ? AppStrings.free : Fmt.pkr(p.entryFeePkr), AppStrings.entryFee),
                      ],
                    ),
                  ),
                  AppSpacing.gapSm,
                  _link(AppStrings.seeReviews(p.ratingCount), Icons.forum_rounded, () => context.push(Routes.reviews(p.id))),
                  AppSpacing.gapXs,
                  _link(AppStrings.whatsNearby, Icons.near_me_rounded, () => context.push(Routes.nearby(p.id))),
                  if (p.photoCredit != null) ...[
                    AppSpacing.gapSm,
                    Text(AppStrings.photoBy(p.photoCredit!), style: text.bodySmall),
                  ],
                ],
              ),
            ),
          ],
        ),
        Positioned(left: AppSpacing.md, top: top + AppSpacing.sm, child: const RoundBackButton()),
        Positioned(
          right: AppSpacing.md,
          top: top + AppSpacing.sm,
          child: RoundIconButton(
            icon: isSaved ? Icons.favorite_rounded : Icons.favorite_border_rounded,
            color: isSaved ? AppColors.danger : null,
            label: isSaved ? AppStrings.removeSaved : AppStrings.addSaved,
            onTap: () => ref.read(userDataProvider.notifier).toggle(UserKeys.saved, p.id),
          ),
        ),
        Positioned(
          left: AppSpacing.lg,
          right: AppSpacing.lg,
          bottom: AppSpacing.md,
          child: SafeArea(
            child: Row(
              children: [
                Expanded(
                  child: Pressable(
                    onTap: _navigate,
                    child: IgnorePointer(
                      child: OutlinedButton(
                        style: OutlinedButton.styleFrom(backgroundColor: AppColors.snow),
                        onPressed: () {},
                        child: const Text(AppStrings.navigate),
                      ),
                    ),
                  ),
                ),
                AppSpacing.gapSm,
                Expanded(child: PrimaryButton(label: AppStrings.iVisited, onPressed: _checkIn)),
              ],
            ),
          ),
        ),
      ],
    );
  }
}

class _MonthStrip extends StatelessWidget {
  const _MonthStrip({required this.months});
  final List<int> months;

  @override
  Widget build(BuildContext context) {
    final style = Theme.of(context).textTheme.labelSmall;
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
                    color: on ? AppColors.teal : AppColors.tealMist,
                    borderRadius: BorderRadius.circular(AppRadius.sm - 1),
                  ),
                  child: Text(letter, style: style?.copyWith(color: on ? AppColors.white : AppColors.muted)),
                );
              },
            ),
          ),
      ],
    );
  }
}
