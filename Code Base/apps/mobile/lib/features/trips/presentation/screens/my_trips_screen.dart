import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../../../../core/constants/app_strings.dart';
import '../../../../core/router/route_names.dart';
import '../../../../core/storage/local_cache.dart';
import '../../../../core/theme/app_colors.dart';
import '../../../../core/theme/app_spacing.dart';
import '../../../../core/utils/formatters.dart';
import '../../../../core/widgets/controls.dart';
import '../../../../core/widgets/motion.dart';
import '../../../../core/widgets/primary_button.dart';
import '../../../../core/widgets/valley_scene.dart';
import '../../data/trip_models.dart';
import '../providers/trips_providers.dart';

class MyTripsScreen extends ConsumerWidget {
  const MyTripsScreen({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final trips = ref.watch(myTripsProvider);
    final text = Theme.of(context).textTheme;
    final hasTrips = trips.isNotEmpty;
    return Scaffold(
      floatingActionButtonLocation: FloatingActionButtonLocation.endFloat,
      floatingActionButton: hasTrips
          ? Padding(
              padding: const EdgeInsets.only(bottom: AppSizes.navClearance - AppSpacing.md),
              child: SizedBox(
                width: 170,
                child: PrimaryButton(
                  accent: true,
                  icon: Icons.add_rounded,
                  label: AppStrings.planTrip,
                  onPressed: () => context.push(Routes.plan),
                ),
              ),
            )
          : null,
      body: SafeArea(
        bottom: false,
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Padding(
              padding: const EdgeInsets.fromLTRB(AppSpacing.lg, AppSpacing.lg, AppSpacing.lg, AppSpacing.md),
              child: Reveal(child: Text(AppStrings.myTrips, style: text.displayMedium)),
            ),
            Expanded(
              child: trips.isEmpty
                  ? const _NoTrips()
                  : ListView.separated(
                      padding: const EdgeInsets.fromLTRB(
                        AppSpacing.lg,
                        0,
                        AppSpacing.lg,
                        AppSizes.fabClearance,
                      ),
                      itemCount: trips.length,
                      separatorBuilder: (_, __) => AppSpacing.gapSm,
                      itemBuilder: (_, i) => Reveal(index: i + 1, child: _TripCard(trip: trips[i])),
                    ),
            ),
          ],
        ),
      ),
    );
  }
}

class _TripCard extends ConsumerWidget {
  const _TripCard({required this.trip});
  final TripListItem trip;

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final text = Theme.of(context).textTheme;
    final saved = ref.watch(localCacheProvider).hasTrip(trip.id);
    final end = trip.startDate.add(Duration(days: trip.days - 1));
    final dates =
        trip.days == 1 ? Fmt.date(trip.startDate) : AppStrings.dateRange(Fmt.date(trip.startDate), Fmt.date(end));
    return Pressable(
      label: trip.title,
      onTap: () => context.push(Routes.trip(trip.id)),
      child: Card(
        clipBehavior: Clip.antiAlias,
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            SizedBox(height: AppSizes.tripScene, child: ValleyScene(kind: SceneKind.forText(trip.title))),
            Padding(
              padding: const EdgeInsets.all(AppSpacing.md - 2),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Row(
                    children: [
                      Expanded(child: Text(trip.title, style: text.headlineSmall)),
                      if (saved) const TagLabel(text: AppStrings.downloaded),
                    ],
                  ),
                  Text('$dates, ${AppStrings.dayCount(trip.days)}', style: text.bodySmall),
                ],
              ),
            ),
          ],
        ),
      ),
    );
  }
}

class _NoTrips extends StatelessWidget {
  const _NoTrips();

  @override
  Widget build(BuildContext context) {
    final text = Theme.of(context).textTheme;
    return ListView(
      padding: const EdgeInsets.only(bottom: AppSizes.navClearance),
      children: [
        const SizedBox(height: AppSizes.exploreHero * 0.8, child: AnimatedValleyScene(ground: AppColors.snow)),
        Padding(
          padding: const EdgeInsets.symmetric(horizontal: AppSpacing.xxl),
          child: Column(
            children: [
              Reveal(child: Text(AppStrings.noTrips, style: text.displaySmall, textAlign: TextAlign.center)),
              AppSpacing.gapSm,
              Reveal(
                index: 1,
                child: Text(
                  AppStrings.noTripsBody,
                  textAlign: TextAlign.center,
                  style: text.bodyLarge?.copyWith(color: AppColors.muted),
                ),
              ),
              AppSpacing.gapLg,
              Reveal(
                index: 2,
                child: PrimaryButton(
                  accent: true,
                  label: AppStrings.planTrip,
                  onPressed: () => context.push(Routes.plan),
                ),
              ),
            ],
          ),
        ),
      ],
    );
  }
}
