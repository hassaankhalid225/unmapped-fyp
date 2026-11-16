import 'package:dio/dio.dart';
import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:latlong2/latlong.dart';

import '../../../core/constants/app_constants.dart';
import '../../../core/constants/app_strings.dart';
import '../../../core/google/google_api.dart';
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

/// Live forecast by day where Open-Meteo covers the date; the plan's own values otherwise.
final tripWeatherProvider = FutureProvider.autoDispose.family<List<WeatherDay?>, Trip>((ref, trip) async {
  final planned = [for (final d in trip.itinerary) d.weather];
  final firstStop = trip.allStops.firstOrNull;
  if (firstStop == null) return planned;
  final daysAway = trip.startDate.difference(DateTime.now()).inDays;
  if (daysAway + trip.days > AppConstants.weatherForecastDays || daysAway < 0) return planned;
  try {
    String day(DateTime d) => d.toIso8601String().substring(0, 10);
    final res = await Dio().get<Json>(
      AppConstants.weatherUrl,
      queryParameters: {
        'latitude': firstStop.place.lat,
        'longitude': firstStop.place.lng,
        'daily': 'weather_code,temperature_2m_max,temperature_2m_min',
        'timezone': 'auto',
        'start_date': day(trip.startDate),
        'end_date': day(trip.startDate.add(Duration(days: trip.days - 1))),
      },
    );
    final daily = res.data!.obj('daily');
    final codes = (daily['weather_code'] as List<dynamic>).cast<num>();
    final highs = (daily['temperature_2m_max'] as List<dynamic>).cast<num>();
    final lows = (daily['temperature_2m_min'] as List<dynamic>).cast<num>();
    return [
      for (var i = 0; i < codes.length; i++)
        WeatherDay(
          code: codes[i].toInt(),
          summary: describeWeather(codes[i].toInt()).$1,
          tMax: highs[i].toDouble(),
          tMin: lows[i].toDouble(),
        ),
    ];
  } on DioException {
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
