import 'dart:math' as math;

import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../../../core/constants/app_strings.dart';
import '../../../../core/theme/app_colors.dart';
import '../../../../core/theme/app_overlay.dart';
import '../../../../core/theme/app_spacing.dart';
import '../../../../core/utils/formatters.dart';
import '../../../../core/widgets/controls.dart';
import '../../../../core/widgets/motion.dart';
import '../../../../core/widgets/state_views.dart';
import '../../domain/prayer_times.dart';
import '../providers/companion_providers.dart';
import '../providers/trips_providers.dart';

String prayerName(Prayer p) => AppStrings.prayerNames[p.name] ?? p.name;

/// Salah times for each trip day, worked out on the phone, plus the qibla bearing.
class PrayerTimesScreen extends ConsumerWidget {
  const PrayerTimesScreen({super.key, required this.tripId});
  final String tripId;

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final days = ref.watch(tripPrayerDaysProvider(tripId));
    final trip = ref.watch(tripControllerProvider(tripId)).valueOrNull;
    final centre = trip == null ? null : tripCentre(trip.allStops.map((s) => (lat: s.place.lat, lng: s.place.lng)));
    final text = Theme.of(context).textTheme;
    final white = text.bodyMedium?.copyWith(color: AppColors.white.withValues(alpha: 0.85));

    return LightStatusBar(
      child: Scaffold(
        backgroundColor: AppColors.forestGreenDark,
        body: SafeArea(
          child: AsyncValueView(
            value: days,
            onRetry: () => ref.invalidate(tripControllerProvider(tripId)),
            data: (list) {
              if (list.isEmpty || centre == null) {
                return const EmptyView(message: AppStrings.noStopsForPrayer, icon: Icons.mosque_rounded);
              }
              final now = DateTime.now();
              final today = list.where((d) => DateUtils.isSameDay(d.date, now)).firstOrNull;
              final next = today?.nextAfter(now);
              final qibla = PrayerTimes.qiblaBearing(centre.lat, centre.lng);
              return ListView(
                padding: const EdgeInsets.all(AppSpacing.lg),
                children: [
                  const Align(alignment: Alignment.centerLeft, child: RoundBackButton()),
                  AppSpacing.gapLg,
                  Text(AppStrings.prayerTimes, style: text.displaySmall?.copyWith(color: AppColors.white)),
                  AppSpacing.gapXs,
                  Text(AppStrings.prayerBody, style: white),
                  if (today != null && next != null) ...[
                    AppSpacing.gapSm,
                    TagLabel(
                      text: AppStrings.nextPrayer(prayerName(next), Fmt.time(today[next])),
                      color: AppColors.marigold,
                      ink: AppColors.ink,
                    ),
                  ],
                  AppSpacing.gapLg,
                  Reveal(child: _QiblaCard(bearing: qibla)),
                  AppSpacing.gapLg,
                  for (final (i, d) in list.indexed)
                    Reveal(
                      index: i + 1,
                      child: _DayCard(day: d, highlight: today == d ? next : null),
                    ),
                  AppSpacing.gapSm,
                  Text(AppStrings.prayerMethod, style: white, textAlign: TextAlign.center),
                ],
              );
            },
          ),
        ),
      ),
    );
  }
}

class _QiblaCard extends StatelessWidget {
  const _QiblaCard({required this.bearing});
  final double bearing;

  static const _dial = 72.0;

  @override
  Widget build(BuildContext context) {
    final text = Theme.of(context).textTheme;
    return Container(
      padding: const EdgeInsets.all(AppSpacing.md),
      decoration: BoxDecoration(color: AppColors.white.withValues(alpha: 0.08), borderRadius: AppRadius.card),
      child: Row(
        children: [
          Container(
            width: _dial,
            height: _dial,
            decoration: BoxDecoration(
              shape: BoxShape.circle,
              border: Border.all(color: AppColors.white.withValues(alpha: 0.4), width: 2),
            ),
            child: Stack(
              alignment: Alignment.center,
              children: [
                Positioned(top: 2, child: Text('N', style: text.labelSmall?.copyWith(color: AppColors.white))),
                Transform.rotate(
                  angle: bearing * math.pi / 180,
                  child: const Icon(Icons.navigation_rounded, color: AppColors.marigold, size: 34),
                ),
              ],
            ),
          ),
          AppSpacing.gapMd,
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(AppStrings.qibla, style: text.titleLarge?.copyWith(color: AppColors.white)),
                Text(AppStrings.qiblaBearing(bearing.round().toString()),
                    style: text.bodyMedium?.copyWith(color: AppColors.white.withValues(alpha: 0.85))),
              ],
            ),
          ),
        ],
      ),
    );
  }
}

class _DayCard extends StatelessWidget {
  const _DayCard({required this.day, this.highlight});
  final PrayerDay day;
  final Prayer? highlight;

  @override
  Widget build(BuildContext context) {
    final text = Theme.of(context).textTheme;
    return Container(
      margin: const EdgeInsets.only(bottom: AppSpacing.sm),
      padding: const EdgeInsets.all(AppSpacing.md),
      decoration: BoxDecoration(color: AppColors.white, borderRadius: AppRadius.card),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text(Fmt.dayDate(day.date), style: text.titleMedium),
          AppSpacing.gapXs,
          for (final p in Prayer.values)
            Container(
              padding: const EdgeInsets.symmetric(vertical: 6, horizontal: AppSpacing.xs),
              decoration: BoxDecoration(
                color: p == highlight ? AppColors.marigoldSoft : null,
                borderRadius: BorderRadius.circular(AppRadius.sm),
              ),
              child: Row(
                children: [
                  Icon(
                    p == Prayer.sunrise ? Icons.wb_twilight_rounded : Icons.access_time_rounded,
                    size: 18,
                    color: p == Prayer.sunrise ? AppColors.muted : AppColors.teal,
                  ),
                  AppSpacing.gapXs,
                  Expanded(
                    child: Text(
                      prayerName(p),
                      style: p == Prayer.sunrise ? text.bodyMedium?.copyWith(color: AppColors.muted) : text.bodyLarge,
                    ),
                  ),
                  Text(Fmt.time(day[p]), style: text.titleSmall),
                ],
              ),
            ),
        ],
      ),
    );
  }
}
