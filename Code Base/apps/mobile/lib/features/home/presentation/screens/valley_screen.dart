import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../../../../core/constants/app_enums.dart';
import '../../../../core/constants/app_strings.dart';
import '../../../../core/router/route_names.dart';
import '../../../../core/theme/app_colors.dart';
import '../../../../core/theme/app_motion.dart';
import '../../../../core/theme/app_spacing.dart';
import '../../../../core/widgets/controls.dart';
import '../../../../core/widgets/motion.dart';
import '../../../../core/widgets/place_image.dart';
import '../../../../core/widgets/primary_button.dart';
import '../../../../core/widgets/valley_scene.dart';
import '../../../../shared/models/place.dart';
import '../../../../core/widgets/state_views.dart';
import '../../../places/presentation/providers/places_providers.dart';
import '../../../trips/data/trip_models.dart';
import '../../../trips/presentation/providers/trips_providers.dart';
import '../../../trips/presentation/widgets/trip_sheets.dart';
import '../../../trips/presentation/widgets/trip_summary_bar.dart';

/// A magazine page for one valley: big photo, numbers, then a photo grid.
class ValleyScreen extends ConsumerStatefulWidget {
  const ValleyScreen({super.key, required this.regionId});
  final String regionId;

  @override
  ConsumerState<ValleyScreen> createState() => _ValleyScreenState();
}

class _ValleyScreenState extends ConsumerState<ValleyScreen> {
  static const _heroHeight = 320.0;
  static const _maxPlaces = 100;
  static const _tileRatio = 0.78;
  PlaceCategory? _filter;

  @override
  Widget build(BuildContext context) => Scaffold(
        body: AsyncValueView(
          value: ref.watch(regionsProvider),
          onRetry: () => ref.invalidate(regionsProvider),
          data: (regions) {
            final region = regions.where((r) => r.id == widget.regionId || r.slug == widget.regionId).firstOrNull;
            return region == null
                ? const EmptyView(message: AppStrings.noResults, icon: Icons.landscape_outlined)
                : _valley(context, region);
          },
        ),
      );

  Widget _valley(BuildContext context, Region region) {
    final text = Theme.of(context).textTheme;
    final PlaceQuery query = (q: null, regionId: region.id, hidden: null, limit: _maxPlaces);
    final placesAsync = ref.watch(placeSearchProvider(query));
    final all = placesAsync.valueOrNull ?? const <PlaceSummary>[];
    final alerts = ref.watch(regionAlertsProvider(region)).valueOrNull ?? const <HazardAlert>[];
    final kinds = all.map((p) => p.category).toSet();
    final shown = _filter == null ? all : all.where((p) => p.category == _filter).toList();
    final hidden = all.where((p) => p.isHidden).length;

    return Stack(
        children: [
          CustomScrollView(
            slivers: [
              SliverAppBar(
                expandedHeight: _heroHeight,
                pinned: true,
                automaticallyImplyLeading: false,
                backgroundColor: AppColors.tealDeep,
                leading: const Padding(padding: EdgeInsets.all(AppSpacing.xxs), child: RoundBackButton()),
                flexibleSpace: FlexibleSpaceBar(
                  titlePadding: const EdgeInsets.only(left: AppSpacing.lg, bottom: AppSpacing.md),
                  title: Text(region.shortName, style: text.headlineMedium?.copyWith(color: AppColors.white)),
                  background: Hero(
                    tag: AppMotion.regionHero(region.slug),
                    child: ValleyScene(kind: SceneKind.forText(region.slug), scrim: SceneScrim.bottom),
                  ),
                ),
              ),
              SliverToBoxAdapter(
                child: Padding(
                  padding: const EdgeInsets.all(AppSpacing.lg),
                  child: Reveal(
                    child: Row(
                      children: [
                        _Number(value: '${all.length}', label: AppStrings.placesCount(all.length).split(' ').last),
                        _Number(value: '$hidden', label: AppStrings.hiddenCount, accent: true),
                        _Number(value: '${kinds.length}', label: AppStrings.interests.split(' ').last.replaceAll('?', '')),
                      ],
                    ),
                  ),
                ),
              ),
              if (alerts.isNotEmpty)
                SliverToBoxAdapter(
                  child: Padding(
                    padding: const EdgeInsets.fromLTRB(AppSpacing.lg, 0, AppSpacing.lg, AppSpacing.md),
                    child: AlertsBanner(alerts: alerts, onTap: () => showAlertsSheet(context, alerts)),
                  ),
                ),
              if (placesAsync.isLoading && all.isEmpty) const SliverToBoxAdapter(child: LoadingView(rows: 3)),
              if (placesAsync.hasError && all.isEmpty)
                SliverToBoxAdapter(
                  child: ErrorView(
                    message: errorMessage(placesAsync.error!),
                    onRetry: () => ref.invalidate(placeSearchProvider(query)),
                  ),
                ),
              SliverToBoxAdapter(
                child: SizedBox(
                  height: AppSizes.pillHeight,
                  child: ListView(
                    scrollDirection: Axis.horizontal,
                    padding: AppSpacing.screenPadding,
                    children: [
                      SelectPill(label: AppStrings.all, selected: _filter == null, onTap: () => setState(() => _filter = null)),
                      for (final k in kinds) ...[
                        AppSpacing.gapXs,
                        SelectPill(label: k.label, selected: _filter == k, onTap: () => setState(() => _filter = k)),
                      ],
                    ],
                  ),
                ),
              ),
              SliverPadding(
                padding: const EdgeInsets.fromLTRB(AppSpacing.lg, AppSpacing.md, AppSpacing.lg, AppSizes.fabClearance / 1.5),
                sliver: SliverGrid.builder(
                  itemCount: shown.length,
                  gridDelegate: const SliverGridDelegateWithFixedCrossAxisCount(
                    crossAxisCount: 2,
                    mainAxisSpacing: AppSpacing.sm,
                    crossAxisSpacing: AppSpacing.sm,
                    childAspectRatio: _tileRatio,
                  ),
                  itemBuilder: (_, i) => Reveal(index: i % 6, child: _PhotoTile(place: shown[i])),
                ),
              ),
            ],
          ),
          Positioned(
            left: AppSpacing.lg,
            right: AppSpacing.lg,
            bottom: AppSpacing.md,
            child: SafeArea(
              child: PrimaryButton(
                accent: true,
                label: AppStrings.planValley(region.shortName),
                trailingIcon: Icons.arrow_forward_rounded,
                onPressed: () {
                  ref.read(planFormProvider.notifier).update((f) => f.copyWith(region: region));
                  context.push(Routes.plan);
                },
              ),
            ),
          ),
        ],
    );
  }
}

class _Number extends StatelessWidget {
  const _Number({required this.value, required this.label, this.accent = false});
  final String value, label;
  final bool accent;

  @override
  Widget build(BuildContext context) {
    final text = Theme.of(context).textTheme;
    return Expanded(
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text(value, style: text.displayMedium?.copyWith(color: accent ? AppColors.dangerText : AppColors.teal)),
          Text(label, style: text.bodySmall),
        ],
      ),
    );
  }
}

class _PhotoTile extends StatelessWidget {
  const _PhotoTile({required this.place});
  final PlaceSummary place;

  @override
  Widget build(BuildContext context) {
    final text = Theme.of(context).textTheme;
    return Pressable(
      label: place.name,
      onTap: () => context.push(Routes.place(place.id)),
      child: ClipRRect(
        borderRadius: AppRadius.card,
        child: Stack(
          fit: StackFit.expand,
          children: [
            PlaceImage(url: place.thumbnail, category: place.category),
            const DecoratedBox(
              decoration: BoxDecoration(
                gradient: LinearGradient(
                  begin: Alignment.center,
                  end: Alignment.bottomCenter,
                  colors: [AppColors.transparent, AppColors.photoScrim],
                ),
              ),
            ),
            if (place.isHidden)
              const Positioned(
                top: AppSpacing.xs,
                left: AppSpacing.xs,
                child: TagLabel(text: AppStrings.hidden, color: AppColors.marigold, ink: AppColors.ink),
              ),
            Positioned(
              left: AppSpacing.sm,
              right: AppSpacing.sm,
              bottom: AppSpacing.sm,
              child: Text(
                place.name,
                maxLines: 2,
                overflow: TextOverflow.ellipsis,
                style: text.titleMedium?.copyWith(color: AppColors.white),
              ),
            ),
          ],
        ),
      ),
    );
  }
}
