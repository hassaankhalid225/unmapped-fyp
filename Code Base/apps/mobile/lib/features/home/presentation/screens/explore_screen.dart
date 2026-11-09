import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../../../../core/constants/app_strings.dart';
import '../../../../core/router/route_names.dart';
import '../../../../core/theme/app_colors.dart';
import '../../../../core/theme/app_motion.dart';
import '../../../../core/theme/app_spacing.dart';
import '../../../../core/widgets/controls.dart';
import '../../../../core/widgets/motion.dart';
import '../../../../core/widgets/valley_scene.dart';
import '../../../auth/presentation/providers/auth_controller.dart';
import '../../../places/presentation/providers/places_providers.dart';
import '../../../places/presentation/widgets/place_row.dart';
import '../../../trips/data/trip_models.dart';
import '../../../trips/presentation/providers/trips_providers.dart';
 
class ExploreScreen extends ConsumerWidget {
  const ExploreScreen({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final text = Theme.of(context).textTheme;
    final name = ref.watch(authControllerProvider.select((s) => s.user?.fullName.split(' ').first));
    final regions = ref.watch(regionsProvider);
    final hidden = ref.watch(hiddenPlacesProvider);
    final topInset = MediaQuery.paddingOf(context).top;

    return Scaffold(
      body: ListView(
        padding: const EdgeInsets.only(bottom: AppSizes.navClearance),
        children: [
          SizedBox(
            height: AppSizes.exploreHero + AppSizes.searchBar / 2,
            child: Stack(
              children: [
                const SizedBox(
                  height: AppSizes.exploreHero,
                  width: double.infinity,
                  child: AnimatedValleyScene(scrim: SceneScrim.top, ground: AppColors.snow),
                ),
                Positioned(
                  left: AppSpacing.lg,
                  right: AppSpacing.lg,
                  top: topInset + AppSpacing.md,
                  child: Row(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Expanded(
                        child: Column(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: [
                            Reveal(
                              child: Text(
                                name == null ? AppStrings.greetingFallback : AppStrings.greeting(name),
                                style: text.titleMedium?.copyWith(color: AppColors.white),
                              ),
                            ),
                            Reveal(
                              index: 1,
                              child: Text(
                                AppStrings.exploreTitle,
                                style: text.displayLarge?.copyWith(color: AppColors.white),
                              ),
                            ),
                          ],
                        ),
                      ),
                      RoundIconButton(
                        icon: Icons.notifications_rounded,
                        label: AppStrings.notifications,
                        onTap: () => context.push(Routes.notifications),
                      ),
                      AppSpacing.gapXs,
                      RoundIconButton(
                        icon: Icons.sos_rounded,
                        label: AppStrings.emergency,
                        color: AppColors.danger,
                        onTap: () => context.push(Routes.emergency),
                      ),
                    ],
                  ),
                ),
                Positioned(
                  left: AppSpacing.lg,
                  right: AppSpacing.lg,
                  bottom: 0,
                  child: Reveal(
                    index: 2,
                    child: Pressable(
                      label: AppStrings.searchHint,
                      onTap: () => context.push(Routes.search),
                      child: Container(
                        height: AppSizes.searchBar,
                        padding: const EdgeInsets.symmetric(horizontal: AppSpacing.md + 2),
                        decoration: BoxDecoration(color: AppColors.white, borderRadius: AppRadius.chip),
                        child: Row(
                          children: [
                            const Icon(Icons.search_rounded, color: AppColors.muted),
                            const SizedBox(width: AppSpacing.sm - 2),
                            Text(AppStrings.searchHint, style: text.bodyLarge?.copyWith(color: AppColors.muted)),
                          ],
                        ),
                      ),
                    ),
                  ),
                ),
              ],
            ),
          ),
          AppSpacing.gapMd,
          const Padding(
            padding: AppSpacing.screenPadding,
            child: Reveal(
              index: 3,
              child: Row(
                children: [
                  _Shortcut(icon: Icons.map_rounded, label: AppStrings.browseMap, route: Routes.map),
                  _Shortcut(icon: Icons.hiking_rounded, label: AppStrings.guides, route: Routes.guides),
                  _Shortcut(icon: Icons.favorite_rounded, label: AppStrings.saved, route: Routes.saved),
                ],
              ),
            ),
          ),
          AppSpacing.gapMd,
          Padding(
            padding: AppSpacing.screenPadding,
            child: Reveal(index: 3, child: Text(AppStrings.pickValley, style: text.headlineSmall)),
          ),
          AppSpacing.gapSm,
          SizedBox(
            height: AppSizes.regionCardHeight,
            child: ListView.separated(
              scrollDirection: Axis.horizontal,
              padding: AppSpacing.screenPadding,
              itemCount: regions.length,
              separatorBuilder: (_, __) => AppSpacing.gapSm,
              itemBuilder: (_, i) => Reveal(index: 4 + i, child: _RegionCard(region: regions[i])),
            ),
          ),
          AppSpacing.gapLg,
          if (hidden.isNotEmpty)
            Padding(
              padding: AppSpacing.screenPadding,
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Reveal(index: 6, child: Text(AppStrings.fewKnow, style: text.headlineSmall)),
                  AppSpacing.gapSm,
                  for (final (i, p) in hidden.indexed) Reveal(index: 7 + i, child: PlaceRow(place: p)),
                ],
              ),
            ),
        ],
      ),
    );
  }
}

class _Shortcut extends StatelessWidget {
  const _Shortcut({required this.icon, required this.label, required this.route});
  final IconData icon;
  final String label, route;

  @override
  Widget build(BuildContext context) => Expanded(
        child: Pressable(
          label: label,
          onTap: () => context.push(route),
          child: Column(
            children: [
              Container(
                width: AppSizes.pillHeight + AppSpacing.sm,
                height: AppSizes.pillHeight + AppSpacing.sm,
                decoration: BoxDecoration(color: AppColors.tealMist, borderRadius: BorderRadius.circular(AppRadius.lg)),
                child: Icon(icon, color: AppColors.teal),
              ),
              const SizedBox(height: AppSpacing.xxs),
              Text(label, style: Theme.of(context).textTheme.labelMedium),
            ],
          ),
        ),
      );
}

class _RegionCard extends ConsumerWidget {
  const _RegionCard({required this.region});
  final Region region;

  static const _gaps = 52.0; // two screen paddings + the gap between cards

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final text = Theme.of(context).textTheme;
    final width = (MediaQuery.sizeOf(context).width - _gaps) / 2;
    return Pressable(
      label: region.name,
      onTap: () {
        ref.read(planFormProvider.notifier).update((f) => f.copyWith(region: region));
        context.push(Routes.valley(region.slug));
      },
      child: SizedBox(
        width: width,
        child: ClipRRect(
          borderRadius: BorderRadius.circular(AppRadius.xl - 4),
          child: Stack(
            fit: StackFit.expand,
            children: [
              Hero(
                tag: AppMotion.regionHero(region.slug),
                child: ValleyScene(kind: SceneKind.forText(region.slug), scrim: SceneScrim.bottom),
              ),
              Positioned(
                left: AppSpacing.md - 2,
                right: AppSpacing.sm,
                bottom: AppSpacing.sm,
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(region.shortName, style: text.headlineMedium?.copyWith(color: AppColors.white)),
                    if (region.subName != null)
                      Text(region.subName!, style: text.labelMedium?.copyWith(color: AppColors.white)),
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
