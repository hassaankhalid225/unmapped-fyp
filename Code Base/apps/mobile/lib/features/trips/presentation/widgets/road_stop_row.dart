import 'package:flutter/material.dart';

import '../../../../core/constants/app_strings.dart';
import '../../../../core/theme/app_colors.dart';
import '../../../../core/theme/app_spacing.dart';
import '../../../../core/utils/formatters.dart';
import '../../../../core/widgets/badges.dart';
import '../../../../core/widgets/milestone.dart';
import '../../../../core/widgets/motion.dart';
import '../../data/trip_models.dart';

/// One stop on the day's road: milestone on the left, details on the right.
class RoadStopRow extends StatelessWidget {
  const RoadStopRow({
    super.key,
    required this.stop,
    required this.index,
    required this.next,
    required this.locked,
    required this.onTap,
    required this.onToggleLock,
  });

  final Stop stop;
  final int index;
  final Stop? next;
  final bool locked;
  final VoidCallback onTap;
  final VoidCallback onToggleLock;

  @override
  Widget build(BuildContext context) {
    final text = Theme.of(context).textTheme;
    final p = stop.place;
    const roadLeft = (AppSizes.milestoneWidth - AppSizes.roadWidth) / 2;
    final following = next;

    return Stack(
      children: [
        Positioned(
          left: roadLeft,
          width: AppSizes.roadWidth,
          top: 0,
          bottom: following == null ? null : 0,
          height: following == null ? AppSizes.milestoneHeight / 2 : null,
          child: const CustomPaint(painter: _RoadPainter()),
        ),
        ConstrainedBox(
          constraints: const BoxConstraints(minHeight: AppSizes.roadRowHeight),
          child: Row(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Milestone(
                number: index + 1,
                hidden: p.isHidden,
                kmToNext: following == null ? null : Fmt.wholeKm(following.travelMeters),
              ),
              const SizedBox(width: AppSpacing.md - 2),
              Expanded(
                child: Pressable(
                  label: AppStrings.stopLabel(index + 1, p.name, p.isHidden),
                  onTap: onTap,
                  child: Padding(
                    padding: const EdgeInsets.only(bottom: AppSpacing.md),
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Text(
                          AppStrings.stopTimes(Fmt.clock(stop.arriveAt), Fmt.clock(stop.departAt)),
                          style: text.titleSmall?.copyWith(color: AppColors.muted),
                        ),
                        Text(p.name, style: text.titleLarge, maxLines: 2, overflow: TextOverflow.ellipsis),
                        AppSpacing.gapXs,
                        Wrap(
                          spacing: AppSpacing.xs,
                          crossAxisAlignment: WrapCrossAlignment.center,
                          children: [
                            if (p.isHidden) const HiddenBadge(),
                            Text(p.category.label, style: text.bodySmall),
                            if (following != null)
                              Text(AppStrings.nextDrive(Fmt.duration(following.travelSeconds)), style: text.bodySmall),
                          ],
                        ),
                      ],
                    ),
                  ),
                ),
              ),
              IconButton(
                tooltip: locked ? AppStrings.unlockPlace : AppStrings.keepPlace,
                onPressed: onToggleLock,
                icon: Icon(
                  locked ? Icons.lock_rounded : Icons.lock_open_rounded,
                  color: locked ? AppColors.teal : AppColors.muted,
                ),
              ),
            ],
          ),
        ),
      ],
    );
  }
}

class _RoadPainter extends CustomPainter {
  const _RoadPainter();

  static const _dash = 8.0;
  static const _gap = 8.0;

  @override
  void paint(Canvas canvas, Size s) {
    canvas.drawRect(Offset.zero & s, Paint()..color = AppColors.asphalt);
    final line = Paint()
      ..color = AppColors.white
      ..strokeWidth = 2;
    for (var y = 0.0; y < s.height; y += _dash + _gap) {
      canvas.drawLine(Offset(s.width / 2, y), Offset(s.width / 2, y + _dash), line);
    }
  }

  @override
  bool shouldRepaint(_RoadPainter oldDelegate) => false;
}
