import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:share_plus/share_plus.dart';

import '../../../../core/constants/app_strings.dart';
import '../../../../core/router/route_names.dart';
import '../../../../core/services/notification_service.dart';
import '../../../account/data/user_data.dart';
import '../../../../core/theme/app_colors.dart';
import '../../../../core/theme/app_motion.dart';
import '../../../../core/theme/app_spacing.dart';
import '../../../../core/utils/formatters.dart';
import '../../../../core/widgets/controls.dart';
import '../../../../core/widgets/motion.dart';
import '../../../../core/widgets/primary_button.dart';
import '../../../../core/widgets/state_views.dart';
import '../../data/trip_models.dart';
import '../providers/trips_providers.dart';
import '../widgets/itinerary_map.dart';
import '../widgets/reroute_sheet.dart';
import '../widgets/road_stop_row.dart';
import '../widgets/trip_sheets.dart';
import '../widgets/trip_summary_bar.dart';

enum _Menu {
  map(AppStrings.fullMap),
  weather(AppStrings.weatherTitle),
  share(AppStrings.shareTrip),
  rename(AppStrings.renameTrip),
  group(AppStrings.groupTrip),
  family(AppStrings.familyShare),
  versions(AppStrings.earlierVersions),
  delete(AppStrings.deleteTrip);

  const _Menu(this.label);
  final String label;
}

class ItineraryScreen extends ConsumerStatefulWidget {
  const ItineraryScreen({super.key, required this.tripId});
  final String tripId;

  @override
  ConsumerState<ItineraryScreen> createState() => _ItineraryScreenState();
}

class _ItineraryScreenState extends ConsumerState<ItineraryScreen> {
  static const _sheetInitial = 0.64;
  static const _sheetMax = 0.94;
  static const _listClearance = 110.0;
  static const _rerouteWidth = 160.0;

  int _day = 0;

  TripController get _ctrl => ref.read(tripControllerProvider(widget.tripId).notifier);

  void _snack(String msg) {
    if (mounted) showSnack(context, msg);
  }

  Future<void> _reroute(Trip trip) async {
    final locked = ref.read(lockedPlacesProvider(widget.tripId));
    final index = _day.clamp(0, trip.itinerary.length - 1);
    final req = await RerouteSheet.show(
      context,
      dayIndex: index,
      dayLabel: Fmt.dayTab(trip.itinerary[index].date),
      locked: locked,
    );
    if (req != null) _ctrl.reroute(req);
  }

  void _download() {
    _ctrl.downloadOffline();
    setState(() {});
    _snack(AppStrings.downloaded);
    if (ref.read(userDataProvider).flag(UserKeys.notifyTrips)) {
      ref.read(notificationServiceProvider).show(AppStrings.downloaded, AppStrings.tripSavedBody(ref.read(tripControllerProvider(widget.tripId)).title));
    }
  }

  Future<void> _rename(Trip trip) async {
    final field = TextEditingController(text: trip.title);
    final name = await showDialog<String>(
      context: context,
      builder: (c) => AlertDialog(
        title: const Text(AppStrings.renameTrip),
        content: TextField(
          controller: field,
          autofocus: true,
          decoration: const InputDecoration(labelText: AppStrings.tripName),
        ),
        actions: [
          TextButton(onPressed: () => Navigator.pop(c), child: const Text(AppStrings.cancel)),
          TextButton(onPressed: () => Navigator.pop(c, field.text.trim()), child: const Text(AppStrings.save)),
        ],
      ),
    );
    field.dispose();
    if (name != null && name.isNotEmpty) _ctrl.rename(name);
  }

  void _share(Trip trip) => SharePlus.instance.share(
        ShareParams(
          text: AppStrings.shareText(
            trip.title,
            Fmt.dayDate(trip.startDate),
            trip.allStops.length,
          ),
        ),
      );

  Future<void> _menu(_Menu choice, Trip trip) async {
    final id = widget.tripId;
    switch (choice) {
      case _Menu.map:
        await context.push<void>(Routes.tripMap(id));
      case _Menu.weather:
        await context.push<void>(Routes.tripWeather(id));
      case _Menu.share:
        _share(trip);
      case _Menu.rename:
        await _rename(trip);
      case _Menu.group:
        await context.push<void>(Routes.tripGroup(id));
      case _Menu.family:
        await context.push<void>(
          ref.read(userDataProvider).shareUntil != null ? Routes.tripFamilyLive(id) : Routes.tripFamily(id),
        );
      case _Menu.versions:
        final v = await showVersionsSheet(context, _ctrl.versions(), trip.version);
        if (v != null) {
          _ctrl.restore(v);
          _snack(AppStrings.restored);
        }
      case _Menu.delete:
        final yes = await confirmDestructive(
          context,
          title: AppStrings.deleteTrip,
          body: AppStrings.deleteTripBody,
          action: AppStrings.delete,
        );
        if (!yes || !mounted) return;
        _ctrl.deleteTrip();
        ref.invalidate(myTripsProvider);
        context.pop();
    }
  }

  @override
  Widget build(BuildContext context) {
    final trip = ref.watch(tripControllerProvider(widget.tripId));
    return Scaffold(body: _buildTrip(context, trip));
  }

  Widget _buildTrip(BuildContext context, Trip trip) {
    final text = Theme.of(context).textTheme;
    final size = MediaQuery.sizeOf(context);
    final top = MediaQuery.paddingOf(context).top;
    final index = trip.itinerary.isEmpty ? 0 : _day.clamp(0, trip.itinerary.length - 1);
    final day = trip.itinerary.isEmpty ? null : trip.itinerary[index];
    final locked = ref.watch(lockedPlacesProvider(widget.tripId));
    final saved = _ctrl.isOffline;
    final firstStop = day != null && index == 0 && day.stops.isNotEmpty ? day.stops.first : null;

    return Stack(
      children: [
        SizedBox(
          height: size.height * (1 - _sheetInitial) + AppSizes.sheetOverlap,
          child: ItineraryMap(
            trip: trip,
            selectedDay: index,
            onStopTap: (s) => context.push(Routes.place(s.place.id)),
          ),
        ),
        DraggableScrollableSheet(
          initialChildSize: _sheetInitial,
          minChildSize: _sheetInitial,
          maxChildSize: _sheetMax,
          builder: (_, scroll) => DecoratedBox(
            decoration: sheetDecoration(),
            child: ListView(
              controller: scroll,
              padding: const EdgeInsets.fromLTRB(AppSpacing.lg, AppSpacing.sm, AppSpacing.lg, _listClearance),
              children: [
                Center(
                  child: Container(
                    width: 44,
                    height: 5,
                    decoration: BoxDecoration(color: AppColors.contour, borderRadius: AppRadius.chip),
                  ),
                ),
                AppSpacing.gapSm,
                Reveal(child: Text(trip.title, style: text.displaySmall)),
                AppSpacing.gapSm,
                Reveal(
                  index: 1,
                  child: TripSummaryBar(trip: trip, onBudgetTap: () => showBudgetSheet(context, trip.budget)),
                ),
                AlertsBanner(alerts: trip.alerts, onTap: () => showAlertsSheet(context, trip.alerts)),
                AppSpacing.gapSm,
                SizedBox(
                  height: AppSpacing.minTapTarget,
                  child: ListView.separated(
                    scrollDirection: Axis.horizontal,
                    itemCount: trip.itinerary.length,
                    separatorBuilder: (_, __) => AppSpacing.gapXs,
                    itemBuilder: (_, i) => SelectPill(
                      label: Fmt.dayTab(trip.itinerary[i].date),
                      selected: i == index,
                      onTap: () => setState(() => _day = i),
                    ),
                  ),
                ),
                AppSpacing.gapSm,
                AnimatedSwitcher(
                  duration: AppMotion.base,
                  layoutBuilder: (current, previous) => Stack(
                    alignment: Alignment.topCenter,
                    children: [...previous, if (current != null) current],
                  ),
                  child: KeyedSubtree(
                    key: ValueKey('${trip.version}-$index'),
                    child: day == null || day.stops.isEmpty
                        ? const Padding(
                            padding: EdgeInsets.symmetric(vertical: AppSpacing.xxxl),
                            child: EmptyView(message: AppStrings.noStopsDay, icon: Icons.route_rounded),
                          )
                        : Column(
                            crossAxisAlignment: CrossAxisAlignment.stretch,
                            children: [
                              if (day.weather != null)
                                Padding(
                                  padding: const EdgeInsets.only(bottom: AppSpacing.sm),
                                  child: Text(
                                    '${day.weather!.summary}, ${day.weather!.tMin?.round()}° to ${day.weather!.tMax?.round()}°',
                                    style: text.bodySmall,
                                  ),
                                ),
                              if (firstStop != null && trip.startLabel != null)
                                Padding(
                                  padding: const EdgeInsets.only(bottom: AppSpacing.sm),
                                  child: Text(
                                    AppStrings.fromStart(
                                      trip.startLabel!,
                                      Fmt.distance(firstStop.travelMeters),
                                      Fmt.duration(firstStop.travelSeconds),
                                    ),
                                    style: text.titleSmall,
                                  ),
                                ),
                              for (final (i, stop) in day.stops.indexed)
                                Reveal(
                                  index: i,
                                  child: RoadStopRow(
                                    stop: stop,
                                    index: i,
                                    next: i + 1 < day.stops.length ? day.stops[i + 1] : null,
                                    locked: locked.contains(stop.place.id),
                                    onTap: () => context.push(Routes.place(stop.place.id)),
                                    onToggleLock: () {
                                      final id = stop.place.id;
                                      ref.read(lockedPlacesProvider(widget.tripId).notifier).update(
                                            (s) => s.contains(id) ? ({...s}..remove(id)) : {...s, id},
                                          );
                                    },
                                  ),
                                ),
                            ],
                          ),
                  ),
                ),
              ],
            ),
          ),
        ),
        Positioned(
          left: AppSpacing.md,
          right: AppSpacing.md,
          top: top + AppSpacing.sm,
          child: Row(
            children: [
              const RoundBackButton(),
              const Spacer(),
              RoundIconButton(
                icon: saved ? Icons.offline_pin_rounded : Icons.download_rounded,
                color: saved ? AppColors.teal : null,
                label: saved ? AppStrings.downloaded : AppStrings.saveOffline,
                onTap: _download,
              ),
              AppSpacing.gapXs,
              PopupMenuButton<_Menu>(
                tooltip: AppStrings.tripOptions,
                onSelected: (c) => _menu(c, trip),
                itemBuilder: (_) => [
                  for (final m in _Menu.values) PopupMenuItem(value: m, child: Text(m.label)),
                ],
                child: Container(
                  width: AppSizes.roundButton,
                  height: AppSizes.roundButton,
                  decoration: const BoxDecoration(color: AppColors.white, shape: BoxShape.circle),
                  child: const Icon(Icons.more_horiz_rounded, color: AppColors.ink),
                ),
              ),
            ],
          ),
        ),
        Positioned(
          right: AppSpacing.lg,
          bottom: AppSpacing.md,
          width: _rerouteWidth,
          child: SafeArea(
            child: PrimaryButton(
              accent: true,
              icon: Icons.alt_route_rounded,
              label: AppStrings.reroute,
              onPressed: trip.itinerary.isEmpty ? null : () => _reroute(trip),
            ),
          ),
        ),
      ],
    );
  }
}
