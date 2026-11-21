import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../../../../core/constants/app_enums.dart';
import '../../../../core/constants/app_strings.dart';
import '../../../../core/theme/app_colors.dart';
import '../../../../core/theme/app_motion.dart';
import '../../../../core/theme/app_spacing.dart';
import '../../../../core/widgets/controls.dart';
import '../../../../core/widgets/motion.dart';
import '../../../../core/widgets/place_image.dart';
import '../../../../core/widgets/primary_button.dart';
import '../../../../core/network/api_exception.dart';
import '../../../../shared/models/user.dart';
import '../../../auth/presentation/providers/auth_controller.dart';

/// Icon grid for interests, stacked radio rows for everything else.
class PreferencesScreen extends ConsumerStatefulWidget {
  const PreferencesScreen({super.key});

  @override
  ConsumerState<PreferencesScreen> createState() => _PreferencesScreenState();
}

class _PreferencesScreenState extends ConsumerState<PreferencesScreen> {
  static const _columns = 4;
  late final UserPreferences _start = ref.read(userPreferencesProvider);
  late Pace _pace = _start.pace;
  late BudgetBand _budget = _start.budget;
  late VehicleType _vehicle = _start.vehicle;
  late final Set<PlaceCategory> _interests = {..._start.effectiveInterests};
  bool _busy = false;

  /// PUT /users/me/preferences. The plan form re-reads them.
  Future<void> _save() async {
    setState(() => _busy = true);
    try {
      await ref.read(authControllerProvider.notifier).setPreferences(
            UserPreferences(pace: _pace, interests: _interests, budget: _budget, vehicle: _vehicle),
          );
      if (!mounted) return;
      showSnack(context, AppStrings.preferencesSaved);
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

    Widget choice<T>(List<T> values, T current, String Function(T) label, ValueChanged<T> pick) => Container(
          decoration: BoxDecoration(color: AppColors.white, borderRadius: AppRadius.card),
          child: Column(
            children: [
              for (final v in values)
                InkWell(
                  onTap: () => setState(() => pick(v)),
                  child: SizedBox(
                    height: AppSpacing.minTapTarget + AppSpacing.xxs,
                    child: Padding(
                      padding: const EdgeInsets.symmetric(horizontal: AppSpacing.md),
                      child: Row(
                        children: [
                          Expanded(child: Text(label(v), style: text.titleMedium)),
                          Icon(
                            v == current ? Icons.radio_button_checked_rounded : Icons.radio_button_off_rounded,
                            color: v == current ? AppColors.teal : AppColors.contour,
                          ),
                        ],
                      ),
                    ),
                  ),
                ),
            ],
          ),
        );

    Widget title(String s) => Padding(
          padding: const EdgeInsets.only(top: AppSpacing.lg, bottom: AppSpacing.xs),
          child: Text(s, style: text.headlineSmall),
        );

    final kinds = PlaceCategory.values.where((c) => c != PlaceCategory.other).toList();

    return Scaffold(
      body: SafeArea(
        child: ListView(
          padding: const EdgeInsets.all(AppSpacing.lg),
          children: [
            const Align(alignment: Alignment.centerLeft, child: RoundBackButton()),
            AppSpacing.gapSm,
            Text(AppStrings.preferences, style: text.displayMedium),
            AppSpacing.gapXs,
            Text(AppStrings.preferencesBody, style: text.bodyLarge?.copyWith(color: AppColors.muted)),
            title(AppStrings.interests),
            GridView.count(
              crossAxisCount: _columns,
              shrinkWrap: true,
              physics: const NeverScrollableScrollPhysics(),
              mainAxisSpacing: AppSpacing.xs,
              crossAxisSpacing: AppSpacing.xs,
              children: [
                for (final c in kinds)
                  Pressable(
                    label: c.label,
                    onTap: () => setState(() => _interests.contains(c) ? _interests.remove(c) : _interests.add(c)),
                    child: AnimatedContainer(
                      duration: AppMotion.base,
                      decoration: BoxDecoration(
                        color: _interests.contains(c) ? AppColors.marigold : AppColors.white,
                        borderRadius: BorderRadius.circular(AppRadius.md),
                      ),
                      child: Column(
                        mainAxisAlignment: MainAxisAlignment.center,
                        children: [
                          Icon(PlaceImage.iconFor(c), color: AppColors.ink),
                          Text(c.label, style: text.labelSmall, maxLines: 1, overflow: TextOverflow.ellipsis),
                        ],
                      ),
                    ),
                  ),
              ],
            ),
            title(AppStrings.howTravel),
            choice(Pace.values, _pace, (p) => '${p.label}, ${p.hint.toLowerCase()}', (p) => _pace = p),
            title(AppStrings.budget),
            choice(BudgetBand.values, _budget, (b) => b.label, (b) => _budget = b),
            title(AppStrings.vehicle),
            choice(VehicleType.values, _vehicle, (v) => v.label, (v) => _vehicle = v),
            AppSpacing.gapXl,
            PrimaryButton(
              accent: true,
              label: AppStrings.savePreferences,
              loading: _busy,
              onPressed: _interests.isEmpty ? null : _save,
            ),
          ],
        ),
      ),
    );
  }
}
