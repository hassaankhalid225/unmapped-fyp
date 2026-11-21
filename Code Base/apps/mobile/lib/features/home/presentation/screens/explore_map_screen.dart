import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../../../../core/constants/app_constants.dart';
import '../../../../core/constants/app_strings.dart';
import '../../../../core/router/route_names.dart';
import '../../../../core/theme/app_colors.dart';
import '../../../../core/theme/app_spacing.dart';
import '../../../../core/widgets/app_map.dart';
import '../../../../core/widgets/controls.dart';
import '../../../../core/widgets/motion.dart';
import '../../../../core/widgets/place_image.dart';
import '../../../../shared/models/place.dart';
import '../../../../shared/models/region.dart';
import '../../../places/presentation/providers/places_providers.dart';

/// Edge-to-edge map with a swipeable strip of place cards.
class ExploreMapScreen extends ConsumerStatefulWidget {
  const ExploreMapScreen({super.key});

  @override
  ConsumerState<ExploreMapScreen> createState() => _ExploreMapScreenState();
}

class _ExploreMapScreenState extends ConsumerState<ExploreMapScreen> {
  static const _cardHeight = 104.0;
  static const _viewport = 0.86;
  final _pages = PageController(viewportFraction: _viewport);
  String? _region;
  bool _hiddenOnly = false;
  int _page = 0;

  @override
  void dispose() {
    _pages.dispose();
    super.dispose();
  }

  void _resetPage() {
    _page = 0;
    if (_pages.hasClients) _pages.jumpToPage(0);
  }

  @override
  Widget build(BuildContext context) {
    final text = Theme.of(context).textTheme;
    final regions = ref.watch(regionsProvider).valueOrNull ?? const <Region>[];
    final PlaceQuery query = (q: null, regionId: _region, hidden: _hiddenOnly ? true : null, limit: AppConstants.searchLimit);
    final placesAsync = ref.watch(placeSearchProvider(query));
    final places = placesAsync.valueOrNull ?? const <PlaceSummary>[];
    final index = places.isEmpty ? 0 : _page.clamp(0, places.length - 1);
    final top = MediaQuery.paddingOf(context).top;

    return Scaffold(
      body: Stack(
        children: [
          Positioned.fill(
            child: AppMap(
              pins: [
                for (final (i, p) in places.indexed)
                  MapPin(
                    id: p.id,
                    point: p.latLng,
                    label: '${i + 1}',
                    hidden: p.isHidden,
                    dimmed: i != index,
                    onTap: () => _pages.animateToPage(i, duration: const Duration(milliseconds: 320), curve: Curves.easeOut),
                  ),
              ],
              fit: places.isEmpty ? const [] : [places[index].latLng],
              fitKey: places.isEmpty ? null : places[index].id,
              padding: const EdgeInsets.only(bottom: _cardHeight + AppSpacing.xl),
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
                    child: ListView(
                      scrollDirection: Axis.horizontal,
                      children: [
                        SelectPill(
                          label: AppStrings.hiddenOnly,
                          accent: true,
                          selected: _hiddenOnly,
                          onTap: () => setState(() {
                            _hiddenOnly = !_hiddenOnly;
                            _resetPage();
                          }),
                        ),
                        for (final r in regions) ...[
                          AppSpacing.gapXs,
                          SelectPill(
                            label: r.shortName,
                            selected: _region == r.id,
                            onTap: () => setState(() {
                              _region = _region == r.id ? null : r.id;
                              _resetPage();
                            }),
                          ),
                        ],
                      ],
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
                height: _cardHeight,
                child: PageView.builder(
                  controller: _pages,
                  itemCount: places.length,
                  onPageChanged: (i) => setState(() => _page = i),
                  itemBuilder: (_, i) {
                    final p = places[i];
                    return Padding(
                      padding: const EdgeInsets.symmetric(horizontal: AppSpacing.xxs),
                      child: Pressable(
                        label: p.name,
                        onTap: () => context.push(Routes.place(p.id)),
                        child: Container(
                          clipBehavior: Clip.antiAlias,
                          decoration: BoxDecoration(color: AppColors.white, borderRadius: AppRadius.card),
                          child: Row(
                            children: [
                              AspectRatio(aspectRatio: 1, child: PlaceImage(url: p.thumbnail, category: p.category)),
                              AppSpacing.gapSm,
                              Expanded(
                                child: Column(
                                  mainAxisAlignment: MainAxisAlignment.center,
                                  crossAxisAlignment: CrossAxisAlignment.start,
                                  children: [
                                    Text(p.name, maxLines: 2, overflow: TextOverflow.ellipsis, style: text.titleMedium),
                                    Text(p.isHidden ? AppStrings.hidden : p.category.label, style: text.bodySmall),
                                  ],
                                ),
                              ),
                            ],
                          ),
                        ),
                      ),
                    );
                  },
                ),
              ),
            ),
          ),
        ],
      ),
    );
  }
}
