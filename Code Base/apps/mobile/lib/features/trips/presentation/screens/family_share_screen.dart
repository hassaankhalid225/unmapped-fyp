import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../../../../core/constants/app_constants.dart';
import '../../../../core/constants/app_strings.dart';
import '../../../../core/network/api_exception.dart';
import '../../../../core/router/route_names.dart';
import '../../../../core/theme/app_colors.dart';
import '../../../../core/theme/app_spacing.dart';
import '../../../../core/widgets/controls.dart';
import '../../../../core/widgets/primary_button.dart';
import '../../data/social_repository.dart';
import '../providers/trips_providers.dart';

/// A consent form: who, how long, and a clear agreement before anything starts.
/// Creates a time-bound share on the server (POST /trips/{id}/shares).
class FamilyShareScreen extends ConsumerStatefulWidget {
  const FamilyShareScreen({super.key, required this.tripId});
  final String tripId;

  @override
  ConsumerState<FamilyShareScreen> createState() => _FamilyShareScreenState();
}

class _FamilyShareScreenState extends ConsumerState<FamilyShareScreen> {
  static const _maxLabel = 80;
  final _who = TextEditingController();
  int _hours = AppConstants.shareHourOptions[1];
  bool _agreed = false;
  bool _busy = false;

  @override
  void dispose() {
    _who.dispose();
    super.dispose();
  }

  Future<void> _start() async {
    final who = _who.text.trim();
    if (who.isEmpty) return showSnack(context, AppStrings.pickPerson);
    setState(() => _busy = true);
    try {
      await ref.read(socialRepositoryProvider).createShare(widget.tripId, recipient: who, hours: _hours);
      ref.invalidate(familySharesProvider(widget.tripId));
      if (mounted) context.pushReplacement(Routes.tripFamilyLive(widget.tripId));
    } on ApiException catch (e) {
      if (mounted) showSnack(context, e.message);
    } finally {
      if (mounted) setState(() => _busy = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    final text = Theme.of(context).textTheme;
    return Scaffold(
      body: SafeArea(
        child: ListView(
          padding: const EdgeInsets.all(AppSpacing.lg),
          children: [
            const Align(alignment: Alignment.centerLeft, child: RoundBackButton()),
            AppSpacing.gapMd,
            const Icon(Icons.shield_moon_rounded, size: 56, color: AppColors.teal),
            AppSpacing.gapSm,
            Text(AppStrings.familyTitle, style: text.displayMedium),
            Text(AppStrings.familyBody, style: text.bodyLarge?.copyWith(color: AppColors.muted)),
            AppSpacing.gapLg,
            Text(AppStrings.whoCanSee, style: text.headlineSmall),
            AppSpacing.gapXs,
            TextField(
              controller: _who,
              maxLength: _maxLabel,
              textCapitalization: TextCapitalization.words,
              decoration: const InputDecoration(hintText: AppStrings.shareWithHint, counterText: ''),
            ),
            AppSpacing.gapMd,
            Text(AppStrings.forHowLong, style: text.headlineSmall),
            AppSpacing.gapXs,
            Wrap(
              spacing: AppSpacing.xs,
              children: [
                for (final h in AppConstants.shareHourOptions)
                  SelectPill(label: AppStrings.hoursLabel(h), selected: _hours == h, onTap: () => setState(() => _hours = h)),
              ],
            ),
            AppSpacing.gapMd,
            CheckboxListTile(
              contentPadding: EdgeInsets.zero,
              controlAffinity: ListTileControlAffinity.leading,
              activeColor: AppColors.teal,
              title: Text(AppStrings.familyConsent, style: text.bodyMedium),
              value: _agreed,
              onChanged: (v) => setState(() => _agreed = v!),
            ),
            AppSpacing.gapMd,
            PrimaryButton(accent: true, label: AppStrings.startSharing, loading: _busy, onPressed: _agreed ? _start : null),
          ],
        ),
      ),
    );
  }
}
