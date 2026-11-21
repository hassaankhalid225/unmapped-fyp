import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:latlong2/latlong.dart';

import '../../../../core/constants/app_enums.dart';
import '../../../../core/constants/app_strings.dart';
import '../../../../core/theme/app_colors.dart';
import '../../../../core/theme/app_spacing.dart';
import '../../../../core/widgets/controls.dart';
import '../../../../core/widgets/app_map.dart';
import '../../../../core/network/api_exception.dart';
import '../../../../core/widgets/motion.dart';
import '../../../../core/widgets/primary_button.dart';
import '../../../auth/presentation/screens/auth_form.dart';
import '../../../../shared/models/region.dart';
import '../../data/places_repository.dart';
import '../providers/places_providers.dart';

class SubmitSpotScreen extends ConsumerStatefulWidget {
  const SubmitSpotScreen({super.key});

  @override
  ConsumerState<SubmitSpotScreen> createState() => _SubmitSpotScreenState();
}

class _SubmitSpotScreenState extends ConsumerState<SubmitSpotScreen> {
  static const _pinLabel = '+';

  final _form = GlobalKey<FormState>();
  final _name = TextEditingController();
  final _how = TextEditingController();
  Region? _region;
  PlaceCategory _type = PlaceCategory.waterfall;
  LatLng? _pin;
  bool _busy = false;

  @override
  void dispose() {
    _name.dispose();
    _how.dispose();
    super.dispose();
  }

  void _chooseRegion(Region r) => setState(() => _region = r);

  /// POST /places/submissions. Goes to moderators; it never reaches a plan before it is verified.
  Future<void> _send() async {
    if (!_form.currentState!.validate()) return;
    if (_region == null) return showSnack(context, AppStrings.needRegion);
    if (_pin == null) return showSnack(context, AppStrings.needPin);
    setState(() => _busy = true);
    try {
      await ref.read(placesRepositoryProvider).submitSpot(
            regionId: _region!.id,
            name: _name.text.trim(),
            lat: _pin!.latitude,
            lng: _pin!.longitude,
            description: '${_type.label}. ${_how.text.trim()}',
          );
      ref.invalidate(mySubmissionsProvider);
      if (!mounted) return;
      showSnack(context, AppStrings.submitted);
      context.pop();
    } on ApiException catch (e) {
      if (mounted) showSnack(context, e.message);
    } finally {
      if (mounted) setState(() => _busy = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    final text = Theme.of(context).textTheme;
    final regions = ref.watch(regionsProvider).valueOrNull ?? const <Region>[];
    final types = PlaceCategory.values.where((c) => c != PlaceCategory.other);
    Widget label(String s) => Padding(
          padding: const EdgeInsets.only(top: AppSpacing.md, bottom: AppSpacing.xs),
          child: Text(s, style: text.titleSmall),
        );

    return Scaffold(
      body: SafeArea(
        child: Form(
          key: _form,
          child: ListView(
            padding: const EdgeInsets.all(AppSpacing.lg),
            children: [
              const Align(alignment: Alignment.centerLeft, child: RoundBackButton()),
              AppSpacing.gapSm,
              Reveal(child: Text(AppStrings.submitTitle, style: text.displayMedium)),
              AppSpacing.gapXs,
              Reveal(
                index: 1,
                child: Text(AppStrings.submitBody, style: text.bodyLarge?.copyWith(color: AppColors.muted)),
              ),
              label(AppStrings.region),
              Wrap(
                spacing: AppSpacing.xs,
                children: [
                  for (final r in regions)
                    SelectPill(label: r.shortName, selected: _region?.id == r.id, onTap: () => _chooseRegion(r)),
                ],
              ),
              label(AppStrings.placeName),
              TextFormField(
                controller: _name,
                textCapitalization: TextCapitalization.words,
                decoration: const InputDecoration(hintText: AppStrings.placeNameHint),
                validator: Validators.notEmpty,
              ),
              label(AppStrings.placeType),
              Wrap(
                spacing: AppSpacing.xs,
                runSpacing: AppSpacing.xs,
                children: [
                  for (final c in types)
                    SelectPill(label: c.label, selected: _type == c, onTap: () => setState(() => _type = c)),
                ],
              ),
              label(AppStrings.whereIsIt),
              ClipRRect(
                borderRadius: AppRadius.card,
                child: SizedBox(
                  height: AppSizes.pickerMap,
                  child: AppMap(
                    pins: [if (_pin != null) MapPin(id: 'pin', point: _pin!, label: _pinLabel, hidden: true)],
                    fit: _region == null ? const [] : [LatLng(_region!.centerLat, _region!.centerLng)],
                    fitKey: _region?.id,
                    onTap: (p) => setState(() => _pin = p),
                  ),
                ),
              ),
              label(AppStrings.howGetThere),
              TextFormField(
                controller: _how,
                minLines: 3,
                maxLines: 5,
                maxLength: 1900,
                decoration: const InputDecoration(hintText: AppStrings.howGetThereHint, counterText: ''),
                validator: Validators.notEmpty,
              ),
              AppSpacing.gapLg,
              PrimaryButton(accent: true, label: AppStrings.sendChecking, loading: _busy, onPressed: _send),
            ],
          ),
        ),
      ),
    );
  }
}
