import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../../../core/constants/app_strings.dart';
import '../../../../core/theme/app_colors.dart';
import '../../../../core/theme/app_spacing.dart';
import '../../../../core/utils/formatters.dart';
import '../../../../core/widgets/controls.dart';
import '../../../../core/widgets/motion.dart';
import '../../../../core/widgets/skeleton.dart';
import '../../../../core/widgets/state_views.dart';
import '../../data/trip_models.dart';
import '../../data/weather_repository.dart';
import '../providers/trips_providers.dart';

/// Deep teal page, one big reading up top and a band for each trip day.
class TripWeatherScreen extends ConsumerWidget {
  const TripWeatherScreen({super.key, required this.tripId});
  final String tripId;

  static const _bandHeight = 92.0;
  static const _coldBelow = 12.0;
  static const _bigIcon = 72.0;

  String _advice(WeatherDay w) {
    final (summary, _) = describeWeather(w.code);
    if (summary == AppStrings.wxRain || summary == AppStrings.wxStorm) return AppStrings.dressRain;
    return (w.tMin ?? _coldBelow) < _coldBelow ? AppStrings.dressWarm : AppStrings.dressFine;
  }

  @override
  Widget build(BuildContext context, WidgetRef ref) => Scaffold(
        backgroundColor: AppColors.tealDeep,
        body: SafeArea(
          child: AsyncValueView(
            value: ref.watch(tripControllerProvider(tripId)),
            onRetry: () => ref.invalidate(tripControllerProvider(tripId)),
            data: (trip) => _weather(context, ref, trip),
          ),
        ),
      );

  Widget _weather(BuildContext context, WidgetRef ref, Trip trip) {
    final text = Theme.of(context).textTheme;
    final forecast = ref.watch(tripWeatherProvider(trip));
    final white = text.bodyLarge?.copyWith(color: AppColors.white);

    return forecast.when(
          loading: () => ListView.separated(
            padding: const EdgeInsets.all(AppSpacing.lg),
            itemCount: trip.days,
            separatorBuilder: (_, __) => AppSpacing.gapSm,
            itemBuilder: (_, __) => ClipRRect(
              borderRadius: AppRadius.card,
              child: const Skeleton(height: _bandHeight),
            ),
          ),
          error: (_, __) => const SizedBox.shrink(),
          data: (days) {
            final first = days.isEmpty ? null : days.first;
            return ListView(
              padding: const EdgeInsets.all(AppSpacing.lg),
              children: [
                const Align(alignment: Alignment.centerLeft, child: RoundBackButton()),
                AppSpacing.gapLg,
                Text(trip.title, style: white),
                if (first != null)
                  Reveal(
                    child: Row(
                      mainAxisAlignment: MainAxisAlignment.spaceBetween,
                      children: [
                        Text('${first.tMax?.round()}°', style: text.displayLarge?.copyWith(color: AppColors.white, fontSize: 88)),
                        Icon(describeWeather(first.code).$2, size: _bigIcon, color: AppColors.marigold),
                      ],
                    ),
                  ),
                if (first != null) Text(_advice(first), style: white),
                AppSpacing.gapXl,
                for (final (i, w) in days.indexed)
                  Reveal(
                    index: i + 1,
                    child: Container(
                      height: _bandHeight,
                      margin: const EdgeInsets.only(bottom: 1),
                      padding: AppSpacing.screenPadding,
                      color: AppColors.white.withValues(alpha: 0.08 + i * 0.03),
                      child: Row(
                        children: [
                          Expanded(
                            child: Column(
                              mainAxisAlignment: MainAxisAlignment.center,
                              crossAxisAlignment: CrossAxisAlignment.start,
                              children: [
                                Text(
                                  Fmt.dayDate(trip.startDate.add(Duration(days: i))),
                                  style: text.titleMedium?.copyWith(color: AppColors.white),
                                ),
                                Text(w?.summary ?? AppStrings.noForecast, style: text.bodySmall?.copyWith(color: AppColors.white)),
                              ],
                            ),
                          ),
                          if (w != null) ...[
                            Icon(describeWeather(w.code).$2, color: AppColors.marigold),
                            AppSpacing.gapSm,
                            Text('${w.tMin?.round()}° / ${w.tMax?.round()}°', style: text.titleMedium?.copyWith(color: AppColors.white)),
                          ],
                        ],
                      ),
                    ),
                  ),
              ],
            );
          },
        );
  }
}
