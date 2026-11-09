import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:latlong2/latlong.dart';

import '../../../../core/theme/app_colors.dart';
import '../../../../core/theme/app_spacing.dart';
import '../../../../core/widgets/app_map.dart';
import '../../data/trip_models.dart';
import '../../data/weather_repository.dart';

const _fadedDay = 0.3;
const _boldWidth = 5;
const _thinWidth = 3;

List<LatLng> tripDayPoints(Trip trip, int selectedDay) {
  final days = trip.itinerary;
  if (days.isEmpty) return const [];
  final points = days[selectedDay.clamp(0, days.length - 1)].stops.map((s) => s.place.latLng).toList();
  return points.isNotEmpty ? points : trip.allStops.map((s) => s.place.latLng).toList();
}

List<MapLine> tripLines(Trip trip, int selectedDay, Map<int, List<LatLng>> roads) => [
      for (final day in trip.itinerary)
        if (day.stops.length > 1)
          MapLine(
            id: 'day-${day.index}',
            points: roads[day.index] ?? day.stops.map((s) => s.place.latLng).toList(),
            color: AppColors.forDay(day.index).withValues(alpha: day.index == selectedDay ? 1 : _fadedDay),
            width: day.index == selectedDay ? _boldWidth : _thinWidth,
          ),
    ];

List<MapPin> tripPins(Trip trip, int selectedDay, ValueChanged<Stop>? onTap) => [
      for (final day in trip.itinerary)
        for (final (i, stop) in day.stops.indexed)
          MapPin(
            id: '${day.index}-${stop.place.id}',
            point: stop.place.latLng,
            label: '${i + 1}',
            hidden: stop.place.isHidden,
            dimmed: day.index != selectedDay,
            onTap: onTap == null ? null : () => onTap(stop),
          ),
    ];

/// Map of the whole trip. The selected day is drawn bold; other days faded.
class ItineraryMap extends ConsumerWidget {
  const ItineraryMap({super.key, required this.trip, required this.selectedDay, this.onStopTap});

  final Trip trip;
  final int selectedDay;
  final ValueChanged<Stop>? onStopTap;

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final roads = ref.watch(tripRoadsProvider(trip)).valueOrNull ?? const {};
    return AppMap(
      pins: tripPins(trip, selectedDay, onStopTap),
      lines: tripLines(trip, selectedDay, roads),
      fit: tripDayPoints(trip, selectedDay),
      fitKey: '${trip.version}-$selectedDay',
      padding: const EdgeInsets.only(top: AppSpacing.xxxl, bottom: AppSizes.sheetOverlap),
    );
  }
}
