import 'dart:async';

import 'package:dio/dio.dart';
import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../../../../core/config/env.dart';
import '../../../../core/constants/app_strings.dart';
import '../../../../core/content/reference_content.dart';
import '../../../../core/google/google_api.dart';
import '../../../../core/theme/app_colors.dart';
import '../../../../core/theme/app_motion.dart';
import '../../../../core/theme/app_spacing.dart';
import '../../../../core/widgets/controls.dart';
import '../../../../shared/models/json.dart';
import '../providers/trips_providers.dart';

/// Address search. Uses Google Places with a key and the city list without one.
class PickStartScreen extends ConsumerStatefulWidget {
  const PickStartScreen({super.key});

  @override
  ConsumerState<PickStartScreen> createState() => _PickStartScreenState();
}

class _PickStartScreenState extends ConsumerState<PickStartScreen> {
  final _q = TextEditingController();
  final _session = GoogleApi.sessionToken();
  Timer? _wait;
  List<PlaceSuggestion> _found = const [];
  bool _locating = false;

  @override
  void dispose() {
    _wait?.cancel();
    _q.dispose();
    super.dispose();
  }

  void _choose(String label, double lat, double lng) {
    ref.read(planFormProvider.notifier).update((f) => f.copyWith(startLabel: label, startLat: lat, startLng: lng));
    context.pop();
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
      if (mounted) _choose(fix.name, fix.point.latitude, fix.point.longitude);
    } on DioException {
      if (mounted) showSnack(context, AppStrings.placesFailed);
    }
  }

  Future<void> _useMyLocation() async {
    setState(() => _locating = true);
    final found = await ref.read(planFormProvider.notifier).useCurrentLocation();
    if (!mounted) return;
    setState(() => _locating = false);
    found ? context.pop() : showSnack(context, AppStrings.locationUnavailable);
  }

  @override
  Widget build(BuildContext context) {
    final text = Theme.of(context).textTheme;
    final term = _q.text.trim().toLowerCase();
    final cities = ref.watch(referenceContentProvider).cities.where((c) => c.str('name').toLowerCase().contains(term));
    final showGoogle = Env.hasGoogleMaps && term.isNotEmpty;

    Widget row(IconData icon, String title, String detail, VoidCallback? onTap) => InkWell(
          onTap: onTap,
          child: Padding(
            padding: const EdgeInsets.symmetric(horizontal: AppSpacing.lg, vertical: AppSpacing.sm),
            child: Row(
              children: [
                Icon(icon, color: AppColors.teal),
                AppSpacing.gapMd,
                Expanded(
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text(title, style: text.titleMedium),
                      if (detail.isNotEmpty) Text(detail, style: text.bodySmall),
                    ],
                  ),
                ),
              ],
            ),
          ),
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
                      decoration: const InputDecoration(hintText: AppStrings.pickStartHint),
                    ),
                  ),
                ],
              ),
            ),
            Expanded(
              child: ListView(
                children: [
                  row(Icons.my_location_rounded, AppStrings.useMyLocation, '', _locating ? null : _useMyLocation),
                  const Divider(height: 1),
                  if (showGoogle)
                    for (final s in _found) row(Icons.place_rounded, s.name, s.detail, () => _pickGoogle(s))
                  else
                    for (final Json c in cities)
                      row(
                        Icons.location_city_rounded,
                        c.str('name'),
                        c.str('detail'),
                        () => _choose(c.str('name'), c.dbl('lat'), c.dbl('lng')),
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
