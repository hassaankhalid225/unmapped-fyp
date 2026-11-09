import 'package:flutter/material.dart';

import '../../../../core/constants/app_strings.dart';
import '../../../../core/theme/app_colors.dart';
import '../../../../core/theme/app_spacing.dart';
import '../../../../core/utils/formatters.dart';
import '../../../../core/widgets/motion.dart';
import '../../data/trip_models.dart';

class TripSummaryBar extends StatelessWidget {
  const TripSummaryBar({super.key, required this.trip, required this.onBudgetTap});
  final Trip trip;
  final VoidCallback onBudgetTap;

  @override
  Widget build(BuildContext context) {
    final text = Theme.of(context).textTheme;
    Widget stat(String value, String label) => Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            FittedBox(fit: BoxFit.scaleDown, child: Text(value, style: text.titleLarge)),
            Text(label, style: text.bodySmall),
          ],
        );

    return Row(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Expanded(child: stat(Fmt.kilometres(trip.totalKm), AppStrings.distance)),
        Expanded(child: stat(Fmt.duration(trip.totalMin * 60), AppStrings.driving)),
        Expanded(child: stat('${trip.hiddenSpots}', AppStrings.hiddenSpots)),
        Expanded(
          child: Pressable(
            onTap: onBudgetTap,
            label: AppStrings.budgetBreakdown,
            child: stat(Fmt.pkr(trip.budget.total), AppStrings.pkrBudget),
          ),
        ),
      ],
    );
  }
}

class AlertsBanner extends StatelessWidget {
  const AlertsBanner({super.key, required this.alerts, required this.onTap});
  final List<HazardAlert> alerts;
  final VoidCallback onTap;

  @override
  Widget build(BuildContext context) {
    if (alerts.isEmpty) return const SizedBox.shrink();
    final worst = alerts.first;
    final danger = worst.severity == 'danger';
    final text = Theme.of(context).textTheme;
    return Padding(
      padding: const EdgeInsets.only(top: AppSpacing.sm),
      child: Pressable(
        onTap: onTap,
        label: AppStrings.alertsTitle,
        child: Container(
          padding: const EdgeInsets.all(AppSpacing.sm),
          decoration: BoxDecoration(
            color: danger ? AppColors.danger.withValues(alpha: 0.14) : AppColors.marigoldSoft,
            borderRadius: BorderRadius.circular(AppRadius.md),
          ),
          child: Row(
            children: [
              Icon(Icons.warning_amber_rounded, size: 20, color: danger ? AppColors.dangerText : AppColors.ink),
              AppSpacing.gapSm,
              Expanded(
                child: Text(
                  alerts.length == 1 ? worst.title : AppStrings.moreAlerts(worst.title, alerts.length - 1),
                  style: text.bodyMedium?.copyWith(fontWeight: FontWeight.w600),
                ),
              ),
              Text(AppStrings.see, style: text.labelMedium),
            ],
          ),
        ),
      ),
    );
  }
}
