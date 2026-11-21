import 'dart:async';

import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../../../core/constants/app_constants.dart';
import '../../../../core/constants/app_strings.dart';
import '../../../../core/storage/local_cache.dart';
import '../../../../core/theme/app_colors.dart';
import '../../../../core/theme/app_motion.dart';
import '../../../../core/theme/app_spacing.dart';
import '../../../../core/theme/app_typography.dart';
import '../../../../core/widgets/controls.dart';
import '../../../../core/widgets/motion.dart';
import '../../../../core/widgets/state_views.dart';
import '../../../../shared/models/place.dart';
import '../../../../shared/models/region.dart';
import '../providers/places_providers.dart';
import '../widgets/place_row.dart';

class SearchScreen extends ConsumerStatefulWidget {
  const SearchScreen({super.key});

  @override
  ConsumerState<SearchScreen> createState() => _SearchScreenState();
}

class _SearchScreenState extends ConsumerState<SearchScreen> {
  final _q = TextEditingController();
  String? _regionId;
  bool _hiddenOnly = false;
  PlaceQuery? _query;
  Timer? _debounce;

  static const _trendingSearches = [
    'Malam Jabba 🎿',
    'Mahodand Lake 🚣',
    'Mushkpuri Top 🥾',
    'Katora Lake 🏔️',
    'Pine Forest 🌲',
    'White Palace 🏛️',
    'Miranjani ⛰️',
    'Chail Valley 🌲',
  ];

  @override
  void dispose() {
    _debounce?.cancel();
    _q.dispose();
    super.dispose();
  }

  bool get _hasQuery => _q.text.trim().isNotEmpty || _hiddenOnly || _regionId != null;

  /// Debounced GET /places with the current filters.
  void _schedule() {
    _debounce?.cancel();
    _debounce = Timer(AppMotion.searchDebounce, () {
      if (!mounted) return;
      setState(() {
        _query = !_hasQuery
            ? null
            : (q: _q.text.trim(), regionId: _regionId, hidden: _hiddenOnly ? true : null, limit: AppConstants.searchLimit);
      });
    });
  }

  void _useQuery(String queryText) {
    // Strip trailing emoji for clean search
    final cleaned = queryText.replaceAll(RegExp(r'[\u{1F300}-\u{1F9FF}]', unicode: true), '').trim();
    _q.text = cleaned;
    _schedule();
    _remember();
  }

  void _remember() {
    final q = _q.text.trim();
    if (q.isNotEmpty) ref.read(localCacheProvider).addRecentSearch(q);
  }

  @override
  Widget build(BuildContext context) {
    final text = Theme.of(context).textTheme;
    final regions = ref.watch(regionsProvider).valueOrNull ?? const <Region>[];
    final recent = ref.watch(localCacheProvider).recentSearches;

    return Scaffold(
      backgroundColor: AppColors.snow,
      body: SafeArea(
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            // Top Search Bar
            Padding(
              padding: const EdgeInsets.fromLTRB(AppSpacing.md, AppSpacing.sm, AppSpacing.lg, 0),
              child: Row(
                children: [
                  const RoundBackButton(),
                  AppSpacing.gapSm,
                  Expanded(
                    child: Container(
                      decoration: BoxDecoration(
                        color: AppColors.white,
                        borderRadius: BorderRadius.circular(AppRadius.pill),
                        border: Border.all(color: AppColors.cardBorder, width: 1.2),
                        boxShadow: const [
                          BoxShadow(
                            color: Color(0x06000000),
                            blurRadius: 6,
                            offset: Offset(0, 2),
                          ),
                        ],
                      ),
                      child: TextField(
                        controller: _q,
                        autofocus: true,
                        textInputAction: TextInputAction.search,
                        onChanged: (_) => _schedule(),
                        onSubmitted: (_) => _remember(),
                        style: const TextStyle(fontSize: 14, fontWeight: FontWeight.w500),
                        decoration: InputDecoration(
                          hintText: AppStrings.searchHint,
                          hintStyle: const TextStyle(color: AppColors.muted, fontSize: 14),
                          prefixIcon: const Icon(Icons.search_rounded, color: AppColors.forestGreen, size: 20),
                          border: InputBorder.none,
                          enabledBorder: InputBorder.none,
                          focusedBorder: InputBorder.none,
                          contentPadding: const EdgeInsets.symmetric(horizontal: 16, vertical: 12),
                          suffixIcon: _q.text.isEmpty
                              ? null
                              : IconButton(
                                  tooltip: AppStrings.clearSearch,
                                  icon: const Icon(Icons.close_rounded, size: 18),
                                  onPressed: () {
                                    _q.clear();
                                    _schedule();
                                  },
                                ),
                        ),
                      ),
                    ),
                  ),
                ],
              ),
            ),

            AppSpacing.gapSm,

            // Filter Pills Bar
            SizedBox(
              height: AppSizes.pillHeight,
              child: ListView(
                scrollDirection: Axis.horizontal,
                padding: AppSpacing.screenPadding,
                children: [
                  SelectPill(
                    label: AppStrings.all,
                    selected: _regionId == null,
                    onTap: () {
                      _regionId = null;
                      _schedule();
                    },
                  ),
                  for (final r in regions) ...[
                    AppSpacing.gapXs,
                    SelectPill(
                      label: r.shortName,
                      selected: _regionId == r.id,
                      onTap: () {
                        _regionId = r.id;
                        _schedule();
                      },
                    ),
                  ],
                  AppSpacing.gapXs,
                  SelectPill(
                    label: '✨ ${AppStrings.hiddenOnly}',
                    accent: true,
                    selected: _hiddenOnly,
                    onTap: () {
                      _hiddenOnly = !_hiddenOnly;
                      _schedule();
                    },
                  ),
                ],
              ),
            ),

            AppSpacing.gapMd,

            // Search Results or Trending Discovery Screen
            Expanded(
              child: AnimatedSwitcher(
                duration: AppMotion.base,
                child: KeyedSubtree(
                  key: ValueKey(_query),
                  child: _body(text, recent),
                ),
              ),
            ),
          ],
        ),
      ),
    );
  }

  Widget _body(TextTheme text, List<String> recent) {
    final query = _query;

    // Initial Discovery State
    if (query == null) {
      return ListView(
        padding: AppSpacing.screenPadding,
        children: [
          // Trending searches
          Text(
            'Trending in Pakistan 🏔️',
            style: AppTypography.serif(size: 18, color: AppColors.ink),
          ),
          AppSpacing.gapSm,
          Wrap(
            spacing: 8,
            runSpacing: 8,
            children: [
              for (final trend in _trendingSearches)
                ActionChip(
                  label: Text(
                    trend,
                    style: const TextStyle(fontSize: 12, fontWeight: FontWeight.w600, color: AppColors.ink),
                  ),
                  backgroundColor: AppColors.white,
                  side: const BorderSide(color: AppColors.cardBorder, width: 1.2),
                  shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(AppRadius.pill)),
                  onPressed: () => _useQuery(trend),
                ),
            ],
          ),

          if (recent.isNotEmpty) ...[
            AppSpacing.gapLg,
            Row(
              mainAxisAlignment: MainAxisAlignment.spaceBetween,
              children: [
                Text(
                  AppStrings.recent,
                  style: AppTypography.serif(size: 18, color: AppColors.ink),
                ),
                TextButton(
                  onPressed: () {
                    // Clear recent searches
                    ref.read(localCacheProvider).clearRecentSearches();
                    setState(() {});
                  },
                  child: const Text('Clear All', style: TextStyle(color: AppColors.muted, fontSize: 12)),
                ),
              ],
            ),
            AppSpacing.gapXs,
            for (final q in recent)
              InkWell(
                borderRadius: AppRadius.card,
                onTap: () => _useQuery(q),
                child: Padding(
                  padding: const EdgeInsets.symmetric(vertical: 8, horizontal: 4),
                  child: Row(
                    children: [
                      const Icon(Icons.history_rounded, size: 18, color: AppColors.muted),
                      AppSpacing.gapSm,
                      Expanded(
                        child: Text(
                          q,
                          style: const TextStyle(fontSize: 14, color: AppColors.ink, fontWeight: FontWeight.w500),
                        ),
                      ),
                      const Icon(Icons.north_west_rounded, size: 14, color: AppColors.mutedLight),
                    ],
                  ),
                ),
              ),
          ],
        ],
      );
    }

    return AsyncValueView(
      value: ref.watch(placeSearchProvider(query)),
      onRetry: () => ref.invalidate(placeSearchProvider(query)),
      data: _results,
    );
  }

  Widget _results(List<PlaceSummary> results) {
    // Empty state
    if (results.isEmpty) {
      return const EmptyView(
        message: AppStrings.noResults,
        icon: Icons.search_off_rounded,
      );
    }

    // Results list
    return ListView.builder(
      padding: AppSpacing.screenPadding,
      keyboardDismissBehavior: ScrollViewKeyboardDismissBehavior.onDrag,
      itemCount: results.length + 1,
      itemBuilder: (_, i) {
        if (i == 0) {
          return Padding(
            padding: const EdgeInsets.only(bottom: AppSpacing.sm),
            child: Row(
              children: [
                Text(
                  AppStrings.resultCount(results.length),
                  style: AppTypography.serif(size: 18, color: AppColors.ink),
                ),
                const Spacer(),
                if (_hiddenOnly)
                  Container(
                    padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 3),
                    decoration: BoxDecoration(
                      color: AppColors.marigoldSoft,
                      borderRadius: BorderRadius.circular(AppRadius.pill),
                    ),
                    child: const Text(
                      'Hidden Spots Only',
                      style: TextStyle(
                        fontSize: 11,
                        fontWeight: FontWeight.w700,
                        color: AppColors.warning,
                      ),
                    ),
                  ),
              ],
            ),
          );
        }
        return Reveal(
          index: i,
          child: GestureDetector(
            onTapDown: (_) => _remember(),
            child: PlaceRow(place: results[i - 1]),
          ),
        );
      },
    );
  }
}
