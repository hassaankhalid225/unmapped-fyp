import 'package:flutter/material.dart';

import '../constants/app_strings.dart';
import '../theme/app_colors.dart';
import '../theme/app_spacing.dart';

Color _capColor(bool hidden) => hidden ? AppColors.marigold : AppColors.teal;
Color _capText(bool hidden) => hidden ? AppColors.ink : AppColors.white;

/// Roadside milestone: stop number on the cap, km to the next stop below.
class Milestone extends StatelessWidget {
  const Milestone({super.key, required this.number, required this.hidden, this.kmToNext});
  final int number;
  final bool hidden;
  final int? kmToNext;

  @override
  Widget build(BuildContext context) {
    final text = Theme.of(context).textTheme;
    return Container(
      width: AppSizes.milestoneWidth,
      height: AppSizes.milestoneHeight,
      clipBehavior: Clip.antiAlias,
      decoration: BoxDecoration(
        color: AppColors.white,
        border: Border.all(color: AppColors.ink, width: 2),
        borderRadius: const BorderRadius.vertical(top: Radius.circular(22), bottom: Radius.circular(6)),
      ),
      child: Column(
        children: [
          Container(
            height: AppSizes.milestoneTop,
            alignment: Alignment.center,
            color: _capColor(hidden),
            child: Text('$number', style: text.titleLarge?.copyWith(color: _capText(hidden), fontSize: 15)),
          ),
          Expanded(
            child: Center(
              child: kmToNext == null
                  ? const SizedBox.shrink()
                  : Text.rich(
                      textAlign: TextAlign.center,
                      TextSpan(
                        style: text.titleLarge?.copyWith(fontSize: 13, height: 1),
                        children: [
                          TextSpan(text: '$kmToNext\n'),
                          TextSpan(text: AppStrings.km, style: text.labelSmall?.copyWith(fontSize: 9, height: 1)),
                        ],
                      ),
                    ),
            ),
          ),
        ],
      ),
    );
  }
}

/// Small milestone shape used as a map marker.
class MilestonePin extends StatelessWidget {
  const MilestonePin({super.key, required this.label, required this.hidden, this.dimmed = false});
  final String label;
  final bool hidden;
  final bool dimmed;

  @override
  Widget build(BuildContext context) => Opacity(
        opacity: dimmed ? 0.45 : 1,
        child: Container(
          alignment: Alignment.center,
          decoration: BoxDecoration(
            color: _capColor(hidden),
            border: Border.all(color: AppColors.white, width: 2),
            borderRadius: const BorderRadius.vertical(top: Radius.circular(14), bottom: Radius.circular(5)),
            boxShadow: const [BoxShadow(blurRadius: 4, color: AppColors.shadow)],
          ),
          child: Text(
            label,
            style: Theme.of(context).textTheme.titleLarge?.copyWith(color: _capText(hidden), fontSize: 13),
          ),
        ),
      );
}
