import 'dart:async';

import 'package:dio/dio.dart';
import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../../../../core/config/env.dart';
import '../../../../core/constants/app_strings.dart';
import '../../../../core/dummy/dummy_data.dart';
import '../../../../core/google/google_api.dart';
import '../../../../core/theme/app_colors.dart';
import '../../../../core/theme/app_motion.dart';
import '../../../../core/theme/app_spacing.dart';
import '../../../../core/widgets/controls.dart';
import '../../../../core/widgets/state_views.dart';
import '../../../../core/widgets/valley_scene.dart';
import '../../../../shared/models/json.dart';
import '../../data/trip_models.dart';
import '../providers/trips_providers.dart';

/// Any destination in Pakistan: Google search with a key, the built-in list without one.
class PickDestinationScreen extends ConsumerStatefulWidget {
  const PickDestinationScreen({super.key});

  @override
  ConsumerState<PickDestinationScreen> createState() => _PickDestinationScreenState();
}

class _PickDestinationScreenState extends ConsumerState<PickDestinationScreen> {
  static const _bannerHeight = 112.0;
  final _q = TextEditingController();
  final _session = GoogleApi.sessionToken();
  Timer? _wait;
  List<PlaceSuggestion> _found = const [];

  @override
  void dispose() {
    _wait?.cancel();
    _q.dispose();
    super.dispose();
  }

  void _choose(Region region) {
    ref.read(planFormProvider.notifier).update((f) => f.copyWith(region: region));
    context.pop();
  }

  void _chooseAt(String name, double lat, double lng) {
    final data = ref.read(dummyDataProvider);
    _choose(Region.fromJson(data.region(DummyData.customRegionId(name, lat, lng))));
  }

  void _typed(String value) {
    setState(() {});
    if (!Env.hasGoogleMaps) return;
    _wait?.cancel();
    if (value.trim().isEmpty) return setState(() => _found = const []);
    _wait = Timer(AppMotion.searchDebounce, () async {
      try {
        final found = await ref.read(googleApiProvider).autocomplete(value.trim(), _session);
        if (mounted) setState(() => _found = found);
      } on DioException {
        if (mounted) showSnack(context, AppStrings.placesFailed);
      }
    });
  }

  Future<void> _pickGoogle(PlaceSuggestion s) async {
    try {
      final fix = await ref.read(googleApiProvider).placeFix(s, _session);
      if (mounted) _chooseAt(fix.name, fix.point.latitude, fix.point.longitude);
    } on DioException {
      if (mounted) showSnack(context, AppStrings.placesFailed);
    }
  }

  @override
  Widget build(BuildContext context) {
    final text = Theme.of(context).textTheme;
    final term = _q.text.trim().toLowerCase();
    bool matches(String s) => s.toLowerCase().contains(term);
    final valleys = ref.watch(regionsProvider).where((r) => matches(r.name)).toList();
    final destinations = ref
        .watch(dummyDataProvider)
        .destinations
        .where((d) => matches(d.str('name')) || matches(d.str('detail')))
        .toList();
    final useGoogle = Env.hasGoogleMaps && term.isNotEmpty;
    final nothing = valleys.isEmpty && (useGoogle ? _found.isEmpty : destinations.isEmpty);

    Widget row(String title, String detail, VoidCallback onTap) => ListTile(
          contentPadding: EdgeInsets.zero,
          leading: const Icon(Icons.place_rounded, color: AppColors.teal),
          title: Text(title, style: text.titleMedium),
          subtitle: detail.isEmpty ? null : Text(detail, style: text.bodySmall),
          onTap: onTap,
        );

    return Scaffold(
      body: SafeArea(
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Padding(
              padding: const EdgeInsets.fromLTRB(AppSpacing.md, AppSpacing.sm, AppSpacing.lg, AppSpacing.sm),
              child: Row(
                children: [
                  const RoundBackButton(),
                  AppSpacing.gapXs,
                  Expanded(
                    child: TextField(
                      controller: _q,
                      autofocus: true,
                      onChanged: _typed,
                      decoration: const InputDecoration(hintText: AppStrings.destinationHint),
                    ),
                  ),
                ],
              ),
            ),
            Expanded(
              child: nothing
                  ? const EmptyView(message: AppStrings.noResults, icon: Icons.search_off_rounded)
                  : ListView(
                      padding: AppSpacing.screenPadding,
                      children: [
                        for (final r in valleys)
                          Padding(
                            padding: const EdgeInsets.only(bottom: AppSpacing.sm),
                            child: InkWell(
                              onTap: () => _choose(r),
                              child: ClipRRect(
                                borderRadius: AppRadius.card,
                                child: SizedBox(
                                  height: _bannerHeight,
                                  child: Stack(
                                    fit: StackFit.expand,
                                    children: [
                                      ValleyScene(kind: SceneKind.forText(r.slug), scrim: SceneScrim.bottom),
                                      Positioned(
                                        left: AppSpacing.md,
                                        bottom: AppSpacing.sm,
                                        child: Text(r.name, style: text.headlineSmall?.copyWith(color: AppColors.white)),
                                      ),
                                    ],
                                  ),
                                ),
                              ),
                            ),
                          ),
                        if (useGoogle)
                          for (final s in _found) row(s.name, s.detail, () => _pickGoogle(s))
                        else
                          for (final Json d in destinations)
                            row(d.str('name'), d.str('detail'), () => _chooseAt(d.str('name'), d.dbl('lat'), d.dbl('lng'))),
                      ],
                    ),
            ),
          ],
        ),
      ),
    );
  }
}
