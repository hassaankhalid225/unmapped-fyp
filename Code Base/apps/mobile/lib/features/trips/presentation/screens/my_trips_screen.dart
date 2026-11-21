import 'dart:async';

import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../../../../core/constants/app_strings.dart';
import '../../../../core/router/route_names.dart';
import '../../../../core/network/api_exception.dart';
import '../../../../core/theme/app_colors.dart';
import '../../../../core/theme/app_spacing.dart';
import '../../../../core/theme/app_typography.dart';
import '../../../../core/utils/formatters.dart';
import '../../../../core/widgets/controls.dart';
import '../../../../core/widgets/motion.dart';
import '../../../../core/widgets/state_views.dart';
import '../../../../core/widgets/valley_scene.dart';
import '../../data/social_repository.dart';
import '../../data/trip_models.dart';
import '../../data/trips_repository.dart';
import '../providers/trips_providers.dart';

class MyTripsScreen extends ConsumerStatefulWidget {
  const MyTripsScreen({super.key});

  @override
  ConsumerState<MyTripsScreen> createState() => _MyTripsScreenState();
}

class _MyTripsScreenState extends ConsumerState<MyTripsScreen> {
  int _selectedFilter = 0; // 0: All, 1: Upcoming, 2: Offline

  /// POST /trips/join/{code}, then open the shared trip.
  Future<void> _join() async {
    final field = TextEditingController();
    final code = await showDialog<String>(
      context: context,
      builder: (c) => AlertDialog(
        title: const Text(AppStrings.joinTrip),
        content: TextField(
          controller: field,
          autofocus: true,
          textCapitalization: TextCapitalization.characters,
          decoration: const InputDecoration(labelText: AppStrings.inviteCode),
        ),
        actions: [
          TextButton(onPressed: () => Navigator.pop(c), child: const Text(AppStrings.cancel)),
          TextButton(onPressed: () => Navigator.pop(c, field.text.trim()), child: const Text(AppStrings.join)),
        ],
      ),
    );
    field.dispose();
    if (code == null || code.isEmpty) return;
    try {
      final tripId = await ref.read(socialRepositoryProvider).join(code);
      ref.invalidate(myTripsProvider);
      if (mounted) unawaited(context.push(Routes.trip(tripId)));
    } on ApiException catch (e) {
      if (mounted) showSnack(context, e.message);
    }
  }

  @override
  Widget build(BuildContext context) {
    final async = ref.watch(myTripsProvider);
    final trips = async.valueOrNull ?? const <TripListItem>[];
    final offlineIds = ref.watch(offlineTripIdsProvider);

    // Apply filtering
    final filtered = trips.where((t) {
      if (_selectedFilter == 1) {
        // Upcoming: start date is within last 1 day or future
        final threshold = DateTime.now().subtract(const Duration(days: 1));
        return t.startDate.isAfter(threshold);
      } else if (_selectedFilter == 2) {
        return offlineIds.contains(t.id);
      }
      return true;
    }).toList();

    return Scaffold(
      backgroundColor: AppColors.snow,
      body: SafeArea(
        bottom: false,
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            // Luxury Header
            Padding(
              padding: const EdgeInsets.fromLTRB(AppSpacing.lg, AppSpacing.md, AppSpacing.lg, 0),
              child: Row(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Expanded(
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Text(
                          'Your Journeys',
                          style: AppTypography.serif(
                            size: 30,
                            weight: FontWeight.w700,
                            color: AppColors.ink,
                          ),
                        ),
                        AppSpacing.gapXs,
                        Text(
                          'AI-crafted routes & verified hidden spots',
                          style: Theme.of(context).textTheme.bodySmall?.copyWith(
                                color: AppColors.muted,
                                letterSpacing: 0.1,
                              ),
                        ),
                      ],
                    ),
                  ),
                  IconButton(
                    tooltip: AppStrings.joinTrip,
                    onPressed: _join,
                    icon: const Icon(Icons.group_add_rounded, color: AppColors.forestGreen),
                  ),
                  InkWell(
                    borderRadius: BorderRadius.circular(AppRadius.pill),
                    onTap: () => context.push(Routes.plan),
                    child: Container(
                      padding: const EdgeInsets.symmetric(horizontal: AppSpacing.md, vertical: AppSpacing.xs + 2),
                      decoration: BoxDecoration(
                        color: AppColors.forestGreen,
                        borderRadius: BorderRadius.circular(AppRadius.pill),
                        boxShadow: const [
                          BoxShadow(
                            color: AppColors.shadow,
                            blurRadius: 8,
                            offset: Offset(0, 3),
                          ),
                        ],
                      ),
                      child: Row(
                        mainAxisSize: MainAxisSize.min,
                        children: [
                          const Icon(Icons.add_rounded, size: 16, color: AppColors.white),
                          AppSpacing.gapXs,
                          Text(
                            'Plan New',
                            style: Theme.of(context).textTheme.labelMedium?.copyWith(
                                  color: AppColors.white,
                                  fontWeight: FontWeight.w700,
                                ),
                          ),
                        ],
                      ),
                    ),
                  ),
                ],
              ),
            ),

            AppSpacing.gapMd,

            // Filter Tabs
            Padding(
              padding: const EdgeInsets.symmetric(horizontal: AppSpacing.lg),
              child: Container(
                padding: const EdgeInsets.all(3),
                decoration: BoxDecoration(
                  color: AppColors.lightGrey,
                  borderRadius: BorderRadius.circular(AppRadius.pill),
                ),
                child: Row(
                  children: [
                    _FilterTab(
                      label: 'All Journeys (${trips.length})',
                      isSelected: _selectedFilter == 0,
                      onTap: () => setState(() => _selectedFilter = 0),
                    ),
                    _FilterTab(
                      label: 'Upcoming',
                      isSelected: _selectedFilter == 1,
                      onTap: () => setState(() => _selectedFilter = 1),
                    ),
                    _FilterTab(
                      label: 'Offline Ready',
                      isSelected: _selectedFilter == 2,
                      onTap: () => setState(() => _selectedFilter = 2),
                    ),
                  ],
                ),
              ),
            ),

            AppSpacing.gapMd,

            // Content List or Empty State
            Expanded(
              child: async.isLoading && trips.isEmpty
                  ? const LoadingView(rows: 3, rowHeight: 200)
                  : async.hasError && trips.isEmpty
                  ? ErrorView(message: errorMessage(async.error!), onRetry: () => ref.invalidate(myTripsProvider))
                  : filtered.isEmpty
                  ? _EmptyTripsView(
                      filterIndex: _selectedFilter,
                      onReset: () => setState(() => _selectedFilter = 0),
                    )
                  : RefreshIndicator(
                      onRefresh: () => ref.refresh(myTripsProvider.future),
                      child: ListView.separated(
                      padding: const EdgeInsets.fromLTRB(
                        AppSpacing.lg,
                        AppSpacing.xs,
                        AppSpacing.lg,
                        AppSizes.fabClearance + AppSpacing.lg,
                      ),
                      itemCount: filtered.length,
                      separatorBuilder: (_, __) => AppSpacing.gapMd,
                      itemBuilder: (context, i) => Reveal(
                        index: i + 1,
                        child: _LuxuryTripCard(
                          trip: filtered[i],
                          onRefresh: () => setState(() {}),
                        ),
                      ),
                    ),
                    ),
            ),
          ],
        ),
      ),
    );
  }
}

class _FilterTab extends StatelessWidget {
  const _FilterTab({
    required this.label,
    required this.isSelected,
    required this.onTap,
  });

  final String label;
  final bool isSelected;
  final VoidCallback onTap;

  @override
  Widget build(BuildContext context) {
    return Expanded(
      child: GestureDetector(
        onTap: onTap,
        child: AnimatedContainer(
          duration: const Duration(milliseconds: 200),
          curve: Curves.easeInOut,
          padding: const EdgeInsets.symmetric(vertical: 8),
          decoration: BoxDecoration(
            color: isSelected ? AppColors.white : Colors.transparent,
            borderRadius: BorderRadius.circular(AppRadius.pill),
            boxShadow: isSelected
                ? const [
                    BoxShadow(
                      color: Color(0x12000000),
                      blurRadius: 4,
                      offset: Offset(0, 2),
                    ),
                  ]
                : null,
          ),
          child: Text(
            label,
            textAlign: TextAlign.center,
            style: Theme.of(context).textTheme.labelSmall?.copyWith(
                  fontWeight: isSelected ? FontWeight.w700 : FontWeight.w500,
                  color: isSelected ? AppColors.forestGreen : AppColors.muted,
                ),
          ),
        ),
      ),
    );
  }
}

class _LuxuryTripCard extends ConsumerWidget {
  const _LuxuryTripCard({required this.trip, required this.onRefresh});
  final TripListItem trip;
  final VoidCallback onRefresh;

  void _confirmDelete(BuildContext context, WidgetRef ref) {
    showDialog<void>(
      context: context,
      builder: (c) => AlertDialog(
        shape: RoundedRectangleBorder(borderRadius: AppRadius.card),
        title: Text(
          AppStrings.deleteTrip,
          style: AppTypography.serif(size: 20, color: AppColors.ink),
        ),
        content: const Text(
          AppStrings.deleteTripBody,
          style: TextStyle(color: AppColors.muted, height: 1.4),
        ),
        actions: [
          TextButton(
            onPressed: () => Navigator.of(c).pop(),
            child: const Text('Cancel', style: TextStyle(color: AppColors.muted)),
          ),
          ElevatedButton(
            style: ElevatedButton.styleFrom(
              backgroundColor: AppColors.danger,
              foregroundColor: AppColors.white,
            ),
            onPressed: () async {
              Navigator.of(c).pop();
              final messenger = ScaffoldMessenger.of(context);
              try {
                await ref.read(tripsRepositoryProvider).delete(trip.id);
                ref.invalidate(myTripsProvider);
                messenger.showSnackBar(
                  const SnackBar(content: Text('Journey removed from your plans.'), behavior: SnackBarBehavior.floating),
                );
              } on ApiException catch (e) {
                messenger.showSnackBar(SnackBar(content: Text(e.message)));
              }
            },
            child: const Text('Delete'),
          ),
        ],
      ),
    );
  }

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final text = Theme.of(context).textTheme;
    final isOffline = ref.watch(offlineTripIdsProvider).contains(trip.id);

    Future<void> download() async {
      final messenger = ScaffoldMessenger.of(context);
      try {
        await ref.read(tripsRepositoryProvider).downloadOffline(trip.id);
        messenger.showSnackBar(
          SnackBar(
            content: Text(isOffline ? 'Offline data refreshed for ${trip.title}!' : 'Downloaded ${trip.title} for offline use!'),
            behavior: SnackBarBehavior.floating,
            backgroundColor: AppColors.forestGreen,
          ),
        );
      } on ApiException catch (e) {
        messenger.showSnackBar(SnackBar(content: Text(e.message)));
      }
    }
    final end = trip.startDate.add(Duration(days: trip.days - 1));
    final dates = trip.days == 1
        ? Fmt.date(trip.startDate)
        : AppStrings.dateRange(Fmt.date(trip.startDate), Fmt.date(end));

    return GestureDetector(
      onTap: () => context.push(Routes.trip(trip.id)),
      child: Card(
        elevation: 0,
        shape: RoundedRectangleBorder(
          borderRadius: AppRadius.card,
          side: const BorderSide(color: AppColors.cardBorder, width: 1.2),
        ),
        clipBehavior: Clip.antiAlias,
        child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          // Scenic Top Header
          SizedBox(
            height: 136,
            child: Stack(
              fit: StackFit.expand,
              children: [
                ValleyScene(kind: SceneKind.forText(trip.title)),
                Container(
                  decoration: const BoxDecoration(
                    gradient: LinearGradient(
                      begin: Alignment.topCenter,
                      end: Alignment.bottomCenter,
                      colors: [
                        Color(0x00000000),
                        Color(0x73000000),
                      ],
                    ),
                  ),
                ),

                // Top Left Pill
                Positioned(
                  top: AppSpacing.sm,
                  left: AppSpacing.sm,
                  child: Container(
                    padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 4),
                    decoration: BoxDecoration(
                      color: isOffline ? AppColors.forestGreen : const Color(0x8C000000),
                      borderRadius: BorderRadius.circular(AppRadius.pill),
                      boxShadow: const [
                        BoxShadow(
                          color: Color(0x33000000),
                          blurRadius: 6,
                          offset: Offset(0, 2),
                        ),
                      ],
                    ),
                    child: Row(
                      mainAxisSize: MainAxisSize.min,
                      children: [
                        Icon(
                          isOffline ? Icons.offline_pin_rounded : Icons.verified_rounded,
                          size: 13,
                          color: AppColors.white,
                        ),
                        const SizedBox(width: 4),
                        Text(
                          isOffline ? 'Offline Ready' : 'AI Feasible Route',
                          style: const TextStyle(
                            fontSize: 11,
                            fontWeight: FontWeight.w700,
                            color: AppColors.white,
                          ),
                        ),
                      ],
                    ),
                  ),
                ),

                // Top Right Action Menu
                Positioned(
                  top: AppSpacing.xs,
                  right: AppSpacing.xs,
                  child: PopupMenuButton<String>(
                    shape: RoundedRectangleBorder(borderRadius: AppRadius.card),
                    icon: Container(
                      padding: const EdgeInsets.all(5),
                      decoration: const BoxDecoration(
                        color: Color(0x66000000),
                        shape: BoxShape.circle,
                      ),
                      child: const Icon(Icons.more_horiz_rounded, color: AppColors.white, size: 18),
                    ),
                    onSelected: (val) {
                      if (val == 'offline') {
                        download();
                      } else if (val == 'delete') {
                        _confirmDelete(context, ref);
                      } else if (val == 'reroute') {
                        context.push(Routes.trip(trip.id));
                      }
                    },
                    itemBuilder: (c) => [
                      PopupMenuItem(
                        value: 'offline',
                        child: Row(
                          children: [
                            Icon(
                              isOffline ? Icons.check_circle_outline : Icons.download_rounded,
                              size: 18,
                              color: AppColors.forestGreen,
                            ),
                            const SizedBox(width: 8),
                            Text(isOffline ? 'Update Offline Copy' : 'Download Offline'),
                          ],
                        ),
                      ),
                      const PopupMenuItem(
                        value: 'reroute',
                        child: Row(
                          children: [
                            Icon(Icons.alt_route_rounded, size: 18, color: AppColors.ink),
                            SizedBox(width: 8),
                            Text('Re-route / Modify'),
                          ],
                        ),
                      ),
                      const PopupMenuDivider(),
                      const PopupMenuItem(
                        value: 'delete',
                        child: Row(
                          children: [
                            Icon(Icons.delete_outline_rounded, size: 18, color: AppColors.danger),
                            SizedBox(width: 8),
                            Text('Delete Journey', style: TextStyle(color: AppColors.danger)),
                          ],
                        ),
                      ),
                    ],
                  ),
                ),

                // Bottom Title Overlay
                Positioned(
                  bottom: AppSpacing.sm,
                  left: AppSpacing.md,
                  right: AppSpacing.md,
                  child: Text(
                    trip.title,
                    maxLines: 1,
                    overflow: TextOverflow.ellipsis,
                    style: AppTypography.serif(
                      size: 20,
                      weight: FontWeight.w700,
                      color: AppColors.white,
                    ),
                  ),
                ),
              ],
            ),
          ),

          // Card Body
          Padding(
            padding: const EdgeInsets.all(AppSpacing.md),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                // Info badges row
                Row(
                  children: [
                    _MetaBadge(
                      icon: Icons.calendar_month_outlined,
                      label: dates,
                    ),
                    AppSpacing.gapSm,
                    _MetaBadge(
                      icon: Icons.timelapse_rounded,
                      label: AppStrings.dayCount(trip.days),
                      color: AppColors.forestGreen,
                    ),
                  ],
                ),

                AppSpacing.gapSm,

                // Highlights Row
                Row(
                  children: [
                    const Icon(Icons.star_rounded, size: 16, color: AppColors.marigold),
                    const SizedBox(width: 4),
                    Text(
                      'Includes verified hidden spots',
                      style: text.bodySmall?.copyWith(
                        color: AppColors.ink,
                        fontWeight: FontWeight.w600,
                      ),
                    ),
                    const Spacer(),
                    Text(
                      '100% Feasible',
                      style: text.bodySmall?.copyWith(
                        color: AppColors.forestGreen,
                        fontWeight: FontWeight.w700,
                      ),
                    ),
                  ],
                ),

                const Padding(
                  padding: EdgeInsets.symmetric(vertical: AppSpacing.sm),
                  child: Divider(height: 1, color: AppColors.line),
                ),

                // Bottom Action Buttons
                Row(
                  children: [
                    // Offline quick toggle
                    InkWell(
                      borderRadius: BorderRadius.circular(AppRadius.pill),
                      onTap: download,
                      child: Container(
                        padding: const EdgeInsets.all(8),
                        decoration: BoxDecoration(
                          color: isOffline ? const Color(0x1A1B4332) : AppColors.lightGrey,
                          shape: BoxShape.circle,
                        ),
                        child: Icon(
                          isOffline ? Icons.cloud_done_rounded : Icons.cloud_download_outlined,
                          size: 19,
                          color: isOffline ? AppColors.forestGreen : AppColors.muted,
                        ),
                      ),
                    ),

                    AppSpacing.gapSm,

                    // View Itinerary Button
                    Expanded(
                      child: ElevatedButton(
                        style: ElevatedButton.styleFrom(
                          backgroundColor: AppColors.forestGreen,
                          foregroundColor: AppColors.white,
                          elevation: 0,
                          padding: const EdgeInsets.symmetric(vertical: 11),
                          shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(AppRadius.pill)),
                        ),
                        onPressed: () => context.push(Routes.trip(trip.id)),
                        child: const Row(
                          mainAxisAlignment: MainAxisAlignment.center,
                          children: [
                            Text(
                              'View Day-by-Day Route',
                              style: TextStyle(fontSize: 13, fontWeight: FontWeight.w700),
                            ),
                            SizedBox(width: 8),
                            Icon(Icons.arrow_forward_rounded, size: 16),
                          ],
                        ),
                      ),
                    ),
                  ],
                ),
              ],
            ),
          ),
        ],
      ),
      ),
    );
  }
}

class _MetaBadge extends StatelessWidget {
  const _MetaBadge({
    required this.icon,
    required this.label,
    this.color,
  });

  final IconData icon;
  final String label;
  final Color? color;

  @override
  Widget build(BuildContext context) {
    final c = color ?? AppColors.muted;
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 4),
      decoration: BoxDecoration(
        color: AppColors.surfaceGrey,
        borderRadius: BorderRadius.circular(AppRadius.pill),
        border: Border.all(color: const Color(0x99E5E7EB)),
      ),
      child: Row(
        mainAxisSize: MainAxisSize.min,
        children: [
          Icon(icon, size: 13, color: c),
          const SizedBox(width: 4),
          Text(
            label,
            style: TextStyle(
              fontSize: 11,
              fontWeight: FontWeight.w600,
              color: c,
            ),
          ),
        ],
      ),
    );
  }
}

class _EmptyTripsView extends StatelessWidget {
  const _EmptyTripsView({
    required this.filterIndex,
    required this.onReset,
  });

  final int filterIndex;
  final VoidCallback onReset;

  @override
  Widget build(BuildContext context) {
    final text = Theme.of(context).textTheme;
    final isFiltered = filterIndex != 0;

    return Center(
      child: SingleChildScrollView(
        padding: const EdgeInsets.symmetric(horizontal: AppSpacing.xxl),
        child: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            Container(
              width: 84,
              height: 84,
              decoration: const BoxDecoration(
                color: Color(0x141B4332),
                shape: BoxShape.circle,
              ),
              child: const Icon(
                Icons.landscape_rounded,
                size: 42,
                color: AppColors.forestGreen,
              ),
            ),
            AppSpacing.gapMd,
            Text(
              isFiltered ? 'No Trips in this Filter' : AppStrings.noTrips,
              style: AppTypography.serif(size: 24, color: AppColors.ink),
              textAlign: TextAlign.center,
            ),
            AppSpacing.gapSm,
            Text(
              isFiltered
                  ? 'No journeys matched your selected filter. Switch back to all journeys or plan a new one.'
                  : AppStrings.noTripsBody,
              textAlign: TextAlign.center,
              style: text.bodyMedium?.copyWith(color: AppColors.muted, height: 1.4),
            ),
            AppSpacing.gapLg,
            if (isFiltered)
              OutlinedButton(
                style: OutlinedButton.styleFrom(
                  foregroundColor: AppColors.forestGreen,
                  side: const BorderSide(color: AppColors.forestGreen),
                  shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(AppRadius.pill)),
                  padding: const EdgeInsets.symmetric(horizontal: 24, vertical: 12),
                ),
                onPressed: onReset,
                child: const Text('Show All Journeys'),
              )
            else
              ElevatedButton.icon(
                style: ElevatedButton.styleFrom(
                  backgroundColor: AppColors.forestGreen,
                  foregroundColor: AppColors.white,
                  shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(AppRadius.pill)),
                  padding: const EdgeInsets.symmetric(horizontal: 24, vertical: 14),
                  elevation: 2,
                ),
                icon: const Icon(Icons.auto_awesome_rounded, size: 18),
                label: const Text(
                  'Plan with AI Optimizer',
                  style: TextStyle(fontWeight: FontWeight.w700, fontSize: 15),
                ),
                onPressed: () => context.push(Routes.plan),
              ),
          ],
        ),
      ),
    );
  }
}
