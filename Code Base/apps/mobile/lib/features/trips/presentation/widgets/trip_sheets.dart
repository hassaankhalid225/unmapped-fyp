import 'package:flutter/material.dart';

import '../../../../core/constants/app_strings.dart';
import '../../../../core/theme/app_colors.dart';
import '../../../../core/theme/app_spacing.dart';
import '../../../../core/utils/formatters.dart';
import '../../data/trip_models.dart';

Future<void> showAlertsSheet(BuildContext context, List<HazardAlert> alerts) => showModalBottomSheet<void>(
      context: context,
      isScrollControlled: true,
      builder: (c) {
        final text = Theme.of(c).textTheme;
        return SafeArea(
          child: ListView(
            shrinkWrap: true,
            padding: const EdgeInsets.fromLTRB(AppSpacing.lg, 0, AppSpacing.lg, AppSpacing.lg),
            children: [
              Text(AppStrings.alertsTitle, style: text.displaySmall),
              AppSpacing.gapMd,
              for (final a in alerts)
                Container(
                  margin: const EdgeInsets.only(bottom: AppSpacing.sm),
                  padding: const EdgeInsets.all(AppSpacing.md),
                  decoration: BoxDecoration(color: AppColors.white, borderRadius: AppRadius.card),
                  child: Row(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Icon(Icons.warning_amber_rounded, color: AppColors.forSeverity(a.severity)),
                      AppSpacing.gapSm,
                      Expanded(
                        child: Column(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: [
                            Text(a.title, style: text.titleMedium),
                            if (a.description != null) Text(a.description!, style: text.bodyMedium),
                          ],
                        ),
                      ),
                    ],
                  ),
                ),
            ],
          ),
        );
      },
    );

Future<void> showBudgetSheet(BuildContext context, Budget b) => showModalBottomSheet<void>(
      context: context,
      builder: (c) {
        final text = Theme.of(c).textTheme;
        Widget line(String label, int value, {bool bold = false}) => Padding(
              padding: const EdgeInsets.symmetric(vertical: AppSpacing.xs),
              child: Row(
                mainAxisAlignment: MainAxisAlignment.spaceBetween,
                children: [
                  Text(label, style: bold ? text.titleLarge : text.bodyLarge),
                  Text(Fmt.pkr(value), style: bold ? text.titleLarge : text.titleMedium),
                ],
              ),
            );
        return SafeArea(
          child: Padding(
            padding: const EdgeInsets.fromLTRB(AppSpacing.lg, 0, AppSpacing.lg, AppSpacing.lg),
            child: Column(
              mainAxisSize: MainAxisSize.min,
              crossAxisAlignment: CrossAxisAlignment.stretch,
              children: [
                Text(AppStrings.budgetBreakdown, style: text.displaySmall),
                AppSpacing.gapMd,
                line(AppStrings.fuel, b.fuel),
                line(AppStrings.entryFees, b.entry),
                line(AppStrings.food, b.food),
                line(AppStrings.stay, b.stay),
                const Divider(),
                line(AppStrings.total, b.total, bold: true),
              ],
            ),
          ),
        );
      },
    );

/// Returns the version number the user chose to restore, if any.
Future<int?> showVersionsSheet(BuildContext context, List<TripVersion> versions, int current) =>
    showModalBottomSheet<int>(
      context: context,
      isScrollControlled: true,
      builder: (c) {
        final text = Theme.of(c).textTheme;
        return SafeArea(
          child: Builder(
            builder: (_) {
              final older = versions.where((v) => v.number != current).toList();
              return ListView(
                shrinkWrap: true,
                padding: const EdgeInsets.fromLTRB(AppSpacing.lg, 0, AppSpacing.lg, AppSpacing.lg),
                children: [
                  Text(AppStrings.earlierVersions, style: text.displaySmall),
                  AppSpacing.gapMd,
                  if (older.isEmpty) Text(AppStrings.noVersions, style: text.bodyLarge),
                  for (final v in older)
                    Container(
                      margin: const EdgeInsets.only(bottom: AppSpacing.xs),
                      padding: const EdgeInsets.only(left: AppSpacing.md, right: AppSpacing.xs),
                      decoration: BoxDecoration(color: AppColors.white, borderRadius: AppRadius.card),
                      child: Row(
                        children: [
                          Expanded(
                            child: Column(
                              crossAxisAlignment: CrossAxisAlignment.start,
                              children: [
                                Text(AppStrings.versionLabel(v.number), style: text.titleMedium),
                                Text(
                                  [
                                    if (v.createdAt != null) Fmt.dayDate(v.createdAt!),
                                    if (v.totalKm != null) Fmt.kilometres(v.totalKm!),
                                  ].join(', '),
                                  style: text.bodySmall,
                                ),
                              ],
                            ),
                          ),
                          TextButton(
                              onPressed: () => Navigator.pop(c, v.number), child: const Text(AppStrings.restore)),
                        ],
                      ),
                    ),
                ],
              );
            },
          ),
        );
      },
    );
