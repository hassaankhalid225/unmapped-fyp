import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../../../../core/router/route_names.dart';
import '../../../../core/theme/app_colors.dart';
import '../../../../core/theme/app_spacing.dart';
import '../../../../core/utils/formatters.dart';
import '../../../../core/widgets/app_map.dart';
import '../../../../core/widgets/controls.dart';
import '../../../../core/widgets/motion.dart';
import '../../../../core/widgets/state_views.dart';
import '../../data/trip_models.dart';
import '../../data/weather_repository.dart';
import '../providers/trips_providers.dart';
import '../widgets/itinerary_map.dart';

/// Nothing but the route: the map fills the screen, days float above it.
class TripMapScreen extends ConsumerStatefulWidget {
  const TripMapScreen({super.key, required this.tripId});
  final String tripId;

  @override
  ConsumerState<TripMapScreen> createState() => _TripMapScreenState();
}

class _TripMapScreenState extends ConsumerState<TripMapScreen> {
  static const _chipHeight = 52.0;
  int _day = 0;

  @override
  Widget build(BuildContext context) => Scaffold(
        body: AsyncValueView(
          value: ref.watch(tripControllerProvider(widget.tripId)),
          onRetry: () => ref.invalidate(tripControllerProvider(widget.tripId)),
          data: _map,
        ),
      );

  Widget _map(Trip trip) {
    final roads = ref.watch(tripRoadsProvider(trip)).valueOrNull ?? const {};
    final text = Theme.of(context).textTheme;
    final top = MediaQuery.paddingOf(context).top;
    final stops = trip.itinerary.isEmpty ? const <Stop>[] : trip.itinerary[_day].stops;

    return Stack(
        children: [
          Positioned.fill(
            child: AppMap(
              pins: tripPins(trip, _day, (s) => context.push(Routes.place(s.place.id))),
              lines: tripLines(trip, _day, roads),
              fit: tripDayPoints(trip, _day),
              fitKey: _day,
              padding: const EdgeInsets.only(top: AppSizes.fabClearance / 2, bottom: AppSizes.fabClearance / 2),
            ),
          ),
          Positioned(
            top: top + AppSpacing.sm,
            left: AppSpacing.md,
            right: 0,
            child: Row(
              children: [
                const RoundBackButton(),
                AppSpacing.gapXs,
                Expanded(
                  child: SizedBox(
                    height: AppSizes.pillHeight,
                    child: ListView.separated(
                      scrollDirection: Axis.horizontal,
                      itemCount: trip.itinerary.length,
                      separatorBuilder: (_, __) => AppSpacing.gapXs,
                      itemBuilder: (_, i) => SelectPill(
                        label: Fmt.dayTab(trip.itinerary[i].date),
                        selected: i == _day,
                        onTap: () => setState(() => _day = i),
                      ),
                    ),
                  ),
                ),
              ],
            ),
          ),
          Positioned(
            left: 0,
            right: 0,
            bottom: AppSpacing.md,
            child: SafeArea(
              child: SizedBox(
                height: _chipHeight,
                child: ListView.separated(
                  scrollDirection: Axis.horizontal,
                  padding: AppSpacing.screenPadding,
                  itemCount: stops.length,
                  separatorBuilder: (_, __) => AppSpacing.gapXs,
                  itemBuilder: (_, i) => Pressable(
                    label: stops[i].place.name,
                    onTap: () => context.push(Routes.place(stops[i].place.id)),
                    child: Container(
                      padding: const EdgeInsets.symmetric(horizontal: AppSpacing.md),
                      alignment: Alignment.center,
                      decoration: BoxDecoration(color: AppColors.white, borderRadius: AppRadius.chip),
                      child: Text('${i + 1}. ${stops[i].place.name}', style: text.titleSmall),
                    ),
                  ),
                ),
              ),
            ),
          ),
        ],
      );
  }
}
