import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:latlong2/latlong.dart';

import '../../../../core/config/env.dart';
import '../../../../core/constants/app_strings.dart';
import '../../../../core/content/reference_content.dart';
import '../../../../core/google/google_api.dart';
import '../../../../core/theme/app_colors.dart';
import '../../../../core/theme/app_spacing.dart';
import '../../../../core/utils/maps_launcher.dart';
import '../../../../core/widgets/controls.dart';
import '../../../../core/widgets/motion.dart';
import '../../../../core/widgets/skeleton.dart';
import '../../../../core/widgets/state_views.dart';
import '../../../../shared/models/place.dart';
import '../providers/places_providers.dart';

enum _Essential {
  fuel('gas_station', AppStrings.fuelStations, Icons.local_gas_station_rounded),
  medical('hospital', AppStrings.hospitals, Icons.local_hospital_rounded),
  food('restaurant', AppStrings.restaurants, Icons.restaurant_rounded),
  cash('atm', AppStrings.cash, Icons.atm_rounded),
  stay('lodging', AppStrings.hotels, Icons.hotel_rounded);

  const _Essential(this.api, this.label, this.icon);
  final String api, label;
  final IconData icon;
}

const _kmPerDegree = 111.0;

/// Google Places when a key is set; otherwise the bundled offline essentials list (static reference content).
final _nearbyProvider =
    FutureProvider.autoDispose.family<List<NearbyPlace>, (double, double, String)>((ref, query) async {
  final (lat, lng, type) = query;
  if (Env.hasGoogleMaps) return ref.watch(googleApiProvider).nearby(LatLng(lat, lng), type);
  final rows = ((ref.watch(referenceContentProvider).essentials[type] as List<dynamic>?) ?? const [])
      .cast<List<dynamic>>();
  return [
    for (final r in rows)
      NearbyPlace(
        name: r[0] as String,
        address: r[1] as String,
        rating: (r[2] as num).toDouble(),
        openNow: r[3] as bool,
        point: LatLng(lat + (r[4] as num) / _kmPerDegree, lng),
      ),
  ];
});

/// Large category buttons on top and a ranked, nearest-first list.
class NearbyScreen extends ConsumerStatefulWidget {
  const NearbyScreen({super.key, required this.placeId});
  final String placeId;

  @override
  ConsumerState<NearbyScreen> createState() => _NearbyScreenState();
}

class _NearbyScreenState extends ConsumerState<NearbyScreen> {
  static const _rowHeight = 78.0;
  static const _skeletonRows = 5;
  _Essential _type = _Essential.fuel;

  @override
  Widget build(BuildContext context) => Scaffold(
        body: AsyncValueView(
          value: ref.watch(placeDetailProvider(widget.placeId)),
          onRetry: () => ref.invalidate(placeDetailProvider(widget.placeId)),
          data: (place) => _body(context, place),
        ),
      );

  Widget _body(BuildContext context, PlaceDetail place) {
    final text = Theme.of(context).textTheme;
    final results = ref.watch(_nearbyProvider((place.lat, place.lng, _type.api)));
    final from = place.latLng;

    return SafeArea(
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Padding(
              padding: const EdgeInsets.fromLTRB(AppSpacing.md, AppSpacing.sm, AppSpacing.lg, AppSpacing.md),
              child: Row(
                children: [
                  const RoundBackButton(),
                  AppSpacing.gapSm,
                  Expanded(
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Text(AppStrings.nearbyTitle, style: text.headlineMedium),
                        Text(AppStrings.nearbyAround(place.name), style: text.bodySmall, maxLines: 1, overflow: TextOverflow.ellipsis),
                      ],
                    ),
                  ),
                ],
              ),
            ),
            Padding(
              padding: const EdgeInsets.symmetric(horizontal: AppSpacing.md),
              child: Row(
                children: [
                  for (final t in _Essential.values)
                    Expanded(
                      child: Pressable(
                        label: t.label,
                        onTap: () => setState(() => _type = t),
                        child: Column(
                          children: [
                            CircleAvatar(
                              radius: 25,
                              backgroundColor: t == _type ? AppColors.teal : AppColors.tealMist,
                              child: Icon(t.icon, color: t == _type ? AppColors.white : AppColors.teal),
                            ),
                            const SizedBox(height: AppSpacing.xxs),
                            Text(t.label, style: text.labelSmall),
                          ],
                        ),
                      ),
                    ),
                ],
              ),
            ),
            if (!Env.hasGoogleMaps)
              Padding(
                padding: const EdgeInsets.fromLTRB(AppSpacing.lg, AppSpacing.sm, AppSpacing.lg, 0),
                child: Text(AppStrings.essentialsOffline, style: text.bodySmall?.copyWith(color: AppColors.muted)),
              ),
            AppSpacing.gapMd,
            Expanded(
              child: results.when(
                loading: () => ListView.separated(
                  padding: AppSpacing.screenPadding,
                  itemCount: _skeletonRows,
                  separatorBuilder: (_, __) => AppSpacing.gapXs,
                  itemBuilder: (_, __) => ClipRRect(
                    borderRadius: AppRadius.card,
                    child: const Skeleton(height: _rowHeight),
                  ),
                ),
                error: (_, __) => ErrorView(
                  message: AppStrings.nearbyFailed,
                  onRetry: () => ref.invalidate(_nearbyProvider((place.lat, place.lng, _type.api))),
                ),
                data: (list) => list.isEmpty
                    ? const EmptyView(message: AppStrings.nothingNearby, icon: Icons.near_me_disabled_rounded)
                    : ListView.separated(
                        padding: const EdgeInsets.fromLTRB(AppSpacing.lg, 0, AppSpacing.lg, AppSpacing.lg),
                        itemCount: list.length,
                        separatorBuilder: (_, __) => const Divider(height: 1),
                        itemBuilder: (_, i) {
                          final n = list[i];
                          final km = const Distance().as(LengthUnit.Meter, from, n.point) / 1000;
                          return Reveal(
                            index: i,
                            child: SizedBox(
                              height: _rowHeight,
                              child: Row(
                                children: [
                                  SizedBox(
                                    width: AppSpacing.xxxl,
                                    child: Text(
                                      km.toStringAsFixed(1),
                                      style: text.headlineSmall?.copyWith(color: AppColors.teal),
                                    ),
                                  ),
                                  Expanded(
                                    child: Column(
                                      mainAxisAlignment: MainAxisAlignment.center,
                                      crossAxisAlignment: CrossAxisAlignment.start,
                                      children: [
                                        Text(n.name, style: text.titleMedium, maxLines: 1, overflow: TextOverflow.ellipsis),
                                        Text(
                                          [
                                            if (n.openNow != null) n.openNow! ? AppStrings.openNow : AppStrings.closedNow,
                                            if (n.rating != null) '${n.rating}',
                                            n.address,
                                          ].join(', '),
                                          style: text.bodySmall,
                                          maxLines: 1,
                                          overflow: TextOverflow.ellipsis,
                                        ),
                                      ],
                                    ),
                                  ),
                                  IconButton(
                                    tooltip: AppStrings.directions,
                                    icon: const Icon(Icons.directions_rounded, color: AppColors.teal),
                                    onPressed: () => openDirections(n.point),
                                  ),
                                ],
                              ),
                            ),
                          );
                        },
                      ),
              ),
            ),
          ],
        ),
    );
  }
}
