import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../../../../core/constants/app_constants.dart';
import '../../../../core/constants/app_strings.dart';
import '../../../../core/dummy/dummy_data.dart';
import '../../../../core/router/route_names.dart';
import '../../../../core/theme/app_colors.dart';
import '../../../../core/theme/app_spacing.dart';
import '../../../../core/widgets/controls.dart';
import '../../../../core/widgets/primary_button.dart';
import '../../../../shared/models/json.dart';
import '../../../account/data/user_data.dart';

/// A consent form: who, how long, and a clear agreement before anything starts.
class FamilyShareScreen extends ConsumerStatefulWidget {
  const FamilyShareScreen({super.key, required this.tripId});
  final String tripId;

  @override
  ConsumerState<FamilyShareScreen> createState() => _FamilyShareScreenState();
}

class _FamilyShareScreenState extends ConsumerState<FamilyShareScreen> {
  final _people = <String>{};
  int _hours = AppConstants.shareHourOptions[1];
  bool _agreed = false;

  void _start() {
    if (_people.isEmpty) return showSnack(context, AppStrings.pickPerson);
    ref.read(userDataProvider.notifier).setAll({
      UserKeys.sharingWith: _people.toList(),
      UserKeys.shareUntil: DateTime.now().add(Duration(hours: _hours)).toIso8601String(),
    });
    context.pushReplacement(Routes.tripFamilyLive(widget.tripId));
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
            for (final Json c in ref.watch(dummyDataProvider).contacts)
              CheckboxListTile(
                contentPadding: EdgeInsets.zero,
                activeColor: AppColors.teal,
                title: Text(c.str('name'), style: text.titleMedium),
                subtitle: Text(c.str('relation'), style: text.bodySmall),
                value: _people.contains(c.str('id')),
                onChanged: (on) => setState(() => on! ? _people.add(c.str('id')) : _people.remove(c.str('id'))),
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
            PrimaryButton(accent: true, label: AppStrings.startSharing, onPressed: _agreed ? _start : null),
          ],
        ),
      ),
    );
  }
}
