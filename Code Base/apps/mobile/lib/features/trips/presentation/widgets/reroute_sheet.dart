import 'package:flutter/material.dart';

import '../../../../core/constants/app_constants.dart';
import '../../../../core/constants/app_strings.dart';
import '../../../../core/theme/app_colors.dart';
import '../../../../core/theme/app_spacing.dart';
import '../../../../core/utils/formatters.dart';
import '../../../../core/widgets/controls.dart';
import '../../../../core/widgets/primary_button.dart';
import '../../data/trip_models.dart';

/// Lets the user choose scope (whole trip / this day) and how much to keep.
class RerouteSheet extends StatefulWidget {
  const RerouteSheet({super.key, required this.dayIndex, required this.dayLabel, required this.locked});
  final int dayIndex;
  final String dayLabel;
  final Set<String> locked;

  static Future<RerouteRequest?> show(
    BuildContext context, {
    required int dayIndex,
    required String dayLabel,
    required Set<String> locked,
  }) =>
      showModalBottomSheet<RerouteRequest>(
        context: context,
        isScrollControlled: true,
        builder: (_) => RerouteSheet(dayIndex: dayIndex, dayLabel: dayLabel, locked: locked),
      );

  @override
  State<RerouteSheet> createState() => _RerouteSheetState();
}

class _RerouteSheetState extends State<RerouteSheet> {
  static const _steps = 4;
  bool _onlyDay = false;
  double _stability = AppConstants.defaultStabilityRatio;

  @override
  Widget build(BuildContext context) {
    final text = Theme.of(context).textTheme;
    final locked = widget.locked.length;
    return SafeArea(
      child: Padding(
        padding: const EdgeInsets.fromLTRB(AppSpacing.lg, 0, AppSpacing.lg, AppSpacing.lg),
        child: Column(
          mainAxisSize: MainAxisSize.min,
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            Text(AppStrings.rerouteTitle, style: text.displaySmall),
            AppSpacing.gapXs,
            Text(AppStrings.rerouteBody, style: text.bodyMedium?.copyWith(color: AppColors.muted)),
            AppSpacing.gapLg,
            Text(AppStrings.rerouteWhat, style: text.titleLarge),
            AppSpacing.gapSm,
            Row(
              children: [
                SelectPill(
                  label: AppStrings.rerouteWholeTrip,
                  selected: !_onlyDay,
                  onTap: () => setState(() => _onlyDay = false),
                ),
                AppSpacing.gapXs,
                SelectPill(
                  label: AppStrings.rerouteOnly(widget.dayLabel),
                  selected: _onlyDay,
                  onTap: () => setState(() => _onlyDay = true),
                ),
              ],
            ),
            AppSpacing.gapLg,
            Row(
              mainAxisAlignment: MainAxisAlignment.spaceBetween,
              children: [
                Text(AppStrings.keepFavourites, style: text.titleLarge),
                Text(Fmt.percent(_stability), style: text.headlineSmall?.copyWith(color: AppColors.teal)),
              ],
            ),
            Slider(
              value: _stability,
              divisions: _steps,
              semanticFormatterCallback: Fmt.percent,
              onChanged: (v) => setState(() => _stability = v),
            ),
            Row(
              mainAxisAlignment: MainAxisAlignment.spaceBetween,
              children: [
                Text(AppStrings.keepNone, style: text.bodySmall),
                Text(AppStrings.keepMost, style: text.bodySmall),
              ],
            ),
            AppSpacing.gapMd,
            Container(
              padding: const EdgeInsets.all(AppSpacing.md - 2),
              decoration: BoxDecoration(color: AppColors.tealMist, borderRadius: AppRadius.card),
              child: Row(
                children: [
                  const Icon(Icons.lock_rounded, size: 20, color: AppColors.ink),
                  AppSpacing.gapSm,
                  Expanded(
                    child: Text(
                      locked == 0 ? AppStrings.lockHint : AppStrings.lockedStay(locked),
                      style: text.bodyMedium?.copyWith(fontWeight: FontWeight.w600),
                    ),
                  ),
                ],
              ),
            ),
            AppSpacing.gapLg,
            PrimaryButton(
              accent: true,
              label: AppStrings.reroute,
              onPressed: () => Navigator.pop(
                context,
                RerouteRequest(
                  dayIndex: _onlyDay ? widget.dayIndex : null,
                  locked: widget.locked,
                  stability: _stability,
                ),
              ),
            ),
          ],
        ),
      ),
    );
  }
}
