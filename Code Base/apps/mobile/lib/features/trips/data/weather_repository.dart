import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:latlong2/latlong.dart';

import '../../../core/constants/api_endpoints.dart';
import '../../../core/constants/app_constants.dart';
import '../../../core/constants/app_strings.dart';
import '../../../core/google/google_api.dart';
import '../../../core/network/api_client.dart';
import '../../../core/network/api_exception.dart';
import '../../../shared/models/json.dart';
import 'trip_models.dart';

/// WMO weather code → words and icon.
(String, IconData) describeWeather(int code) => switch (code) {
      0 => (AppStrings.wxClear, Icons.wb_sunny_rounded),
      1 || 2 => (AppStrings.wxPartly, Icons.wb_cloudy_rounded),
      3 => (AppStrings.wxCloudy, Icons.cloud_rounded),
      45 || 48 => (AppStrings.wxFog, Icons.foggy),
      >= 51 && <= 67 || >= 80 && <= 82 => (AppStrings.wxRain, Icons.water_drop_rounded),
      >= 71 && <= 77 || 85 || 86 => (AppStrings.wxSnow, Icons.ac_unit_rounded),
      >= 95 => (AppStrings.wxStorm, Icons.thunderstorm_rounded),
      _ => (AppStrings.wxCloudy, Icons.cloud_rounded),
    };

/// Live forecast by day from GET /weather/daily where it covers the trip; the plan's own values otherwise.
final tripWeatherProvider = FutureProvider.autoDispose.family<List<WeatherDay?>, Trip>((ref, trip) async {
  final planned = [for (final d in trip.itinerary) d.weather];
  final firstStop = trip.allStops.firstOrNull;
  if (firstStop == null) return planned;
  final daysAway = trip.startDate.difference(DateTime.now()).inDays;
  if (daysAway < 0 || daysAway + trip.days > AppConstants.weatherForecastDays) return planned;
  try {
    final res = await ref.watch(apiClientProvider).get<List<dynamic>>(
      ApiEndpoints.weatherDaily,
      query: {
        'lat': firstStop.place.lat,
        'lng': firstStop.place.lng,
        'start': trip.startDate.toIso8601String().substring(0, 10),
        'days': trip.days,
      },
    );
    final live = res.cast<Json>().map(WeatherDay.fromJson).toList();
    return [for (var i = 0; i < trip.days; i++) i < live.length ? live[i] : (i < planned.length ? planned[i] : null)];
  } on ApiException {
    return planned;
  }
});

/// Road lines per day from itinerary geometry or Google/OSRM; straight lines are drawn as fallback.
final tripRoadsProvider = FutureProvider.autoDispose.family<Map<int, List<LatLng>>, Trip>((ref, trip) async {
  final api = ref.watch(googleApiProvider);
  final roads = <int, List<LatLng>>{};
  for (final d in trip.itinerary) {
    if (d.roadPolyline.isNotEmpty) {
      roads[d.index] = d.roadPolyline;
    } else {
      final line = await api.road(d.stops.map((s) => s.place.latLng).toList());
      if (line != null) roads[d.index] = line;
    }
  }
  return roads;
});
