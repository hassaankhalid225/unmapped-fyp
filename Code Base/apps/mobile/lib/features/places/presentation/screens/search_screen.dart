import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../../../core/constants/app_constants.dart';
import '../../../../core/constants/app_strings.dart';
import '../../../../core/storage/local_cache.dart';
import '../../../../core/theme/app_motion.dart';
import '../../../../core/theme/app_spacing.dart';
import '../../../../core/widgets/controls.dart';
import '../../../../core/widgets/motion.dart';
import '../../../../core/widgets/state_views.dart';
import '../../../../shared/models/place.dart';
import '../../../trips/presentation/providers/trips_providers.dart';
import '../../data/places_repository.dart';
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
  List<PlaceSummary>? _results;

  @override
  void dispose() {
    _q.dispose();
    super.dispose();
  }

  bool get _hasQuery => _q.text.trim().isNotEmpty || _hiddenOnly || _regionId != null;

  void _schedule() => setState(() {
        _results = !_hasQuery
            ? null
            : ref.read(placesRepositoryProvider).search(
                  q: _q.text.trim(),
                  regionId: _regionId,
                  hidden: _hiddenOnly ? true : null,
                  limit: AppConstants.searchLimit,
                );
      });

  void _useRecent(String q) {
    _q.text = q;
    _schedule();
  }

  void _remember() {
    final q = _q.text.trim();
    if (q.isNotEmpty) ref.read(localCacheProvider).addRecentSearch(q);
  }

  @override
  Widget build(BuildContext context) {
    final text = Theme.of(context).textTheme;
    final regions = ref.watch(regionsProvider);
    final recent = ref.watch(localCacheProvider).recentSearches;

    return Scaffold(
      body: SafeArea(
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Padding(
              padding: const EdgeInsets.fromLTRB(AppSpacing.md, AppSpacing.sm, AppSpacing.lg, 0),
              child: Row(
                children: [
                  const RoundBackButton(),
                  AppSpacing.gapXs,
                  Expanded(
                    child: TextField(
                      controller: _q,
                      autofocus: true,
                      textInputAction: TextInputAction.search,
                      onChanged: (_) => _schedule(),
                      onSubmitted: (_) => _remember(),
                      decoration: InputDecoration(
                        hintText: AppStrings.searchHint,
                        suffixIcon: _q.text.isEmpty
                            ? null
                            : IconButton(
                                tooltip: AppStrings.clearSearch,
                                icon: const Icon(Icons.close_rounded),
                                onPressed: () {
                                  _q.clear();
                                  _schedule();
                                },
                              ),
                      ),
                    ),
                  ),
                ],
              ),
            ),
            AppSpacing.gapSm,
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
                    label: AppStrings.hiddenOnly,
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
            Expanded(
              child: AnimatedSwitcher(
                duration: AppMotion.base,
                child: KeyedSubtree(key: ValueKey(_results?.length ?? -1), child: _body(text, recent)),
              ),
            ),
          ],
        ),
      ),
    );
  }

  Widget _body(TextTheme text, List<String> recent) {
    final results = _results;
    if (results == null) {
      if (recent.isEmpty) return const EmptyView(message: AppStrings.searchStart, icon: Icons.search_rounded);
      return ListView(
        padding: AppSpacing.screenPadding,
        children: [
          Text(AppStrings.recent, style: text.headlineSmall),
          AppSpacing.gapXs,
          for (final q in recent)
            InkWell(
              onTap: () => _useRecent(q),
              child: SizedBox(
                height: AppSpacing.minTapTarget,
                child: Align(alignment: Alignment.centerLeft, child: Text(q, style: text.bodyLarge)),
              ),
            ),
        ],
      );
    }
    if (results.isEmpty) return const EmptyView(message: AppStrings.noResults, icon: Icons.search_off_rounded);
    return ListView.builder(
      padding: AppSpacing.screenPadding,
      keyboardDismissBehavior: ScrollViewKeyboardDismissBehavior.onDrag,
      itemCount: results.length + 1,
      itemBuilder: (_, i) {
        if (i == 0) {
          return Padding(
            padding: const EdgeInsets.only(bottom: AppSpacing.sm),
            child: Text(AppStrings.resultCount(results.length), style: text.headlineSmall),
          );
        }
        return Reveal(
          index: i,
          child: GestureDetector(onTapDown: (_) => _remember(), child: PlaceRow(place: results[i - 1])),
        );
      },
    );
  }
}
