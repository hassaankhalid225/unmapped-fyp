import 'package:flutter/material.dart';

import '../constants/app_strings.dart';
import '../theme/app_colors.dart';
import '../theme/app_spacing.dart';
import '../utils/formatters.dart';

class HiddenBadge extends StatelessWidget {
  const HiddenBadge({super.key, this.compact = false});
  final bool compact;

  @override
  Widget build(BuildContext context) => Container(
        padding: EdgeInsets.symmetric(horizontal: compact ? 6 : 9, vertical: compact ? 2 : AppSpacing.xxs),
        decoration: BoxDecoration(color: AppColors.marigold, borderRadius: BorderRadius.circular(9)),
        child: compact
            ? const Icon(Icons.auto_awesome_rounded, size: 12, color: AppColors.ink, semanticLabel: AppStrings.hidden)
            : Text(
                AppStrings.hidden,
                style: Theme.of(context).textTheme.labelSmall?.copyWith(color: AppColors.ink),
              ),
      );
}

class CredibilityPill extends StatelessWidget {
  const CredibilityPill({super.key, required this.value});
  final double value;

  @override
  Widget build(BuildContext context) {
    final color = value >= 0.8 ? AppColors.success : (value >= 0.6 ? AppColors.warning : AppColors.danger);
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: AppSpacing.xs, vertical: 3),
      decoration: BoxDecoration(color: color.withValues(alpha: 0.12), borderRadius: AppRadius.chip),
      child: Row(
        mainAxisSize: MainAxisSize.min,
        children: [
          Icon(Icons.verified_rounded, size: 14, color: color),
          const SizedBox(width: AppSpacing.xxs),
          Text(Fmt.percent(value), style: Theme.of(context).textTheme.labelSmall?.copyWith(color: color)),
        ],
      ),
    );
  }
}

class InfoChip extends StatelessWidget {
  const InfoChip({super.key, required this.icon, required this.label});
  final IconData icon;
  final String label;

  @override
  Widget build(BuildContext context) {
    final muted = Theme.of(context).textTheme.bodySmall?.color;
    return Row(
      mainAxisSize: MainAxisSize.min,
      children: [
        Icon(icon, size: 14, color: muted),
        const SizedBox(width: AppSpacing.xxs),
        Text(label, style: Theme.of(context).textTheme.bodySmall),
      ],
    );
  }
}
