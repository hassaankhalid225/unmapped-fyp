import 'dart:ui' show PathMetric;

import 'package:flutter/material.dart';

import '../../../../core/constants/app_strings.dart';
import '../../../../core/theme/app_colors.dart';
import '../../../../core/theme/app_motion.dart';
import '../../../../core/theme/app_spacing.dart';
import '../../../../core/widgets/motion.dart';
import '../../../../core/widgets/valley_scene.dart';

/// Full-screen wait while the planner works: a trail draws itself up the valley.
class GeneratingView extends StatefulWidget {
  const GeneratingView({super.key, this.regionName});
  final String? regionName;

  @override
  State<GeneratingView> createState() => _GeneratingViewState();
}

class _GeneratingViewState extends State<GeneratingView> with SingleTickerProviderStateMixin {
  late final AnimationController _c = AnimationController(vsync: this, duration: AppMotion.loop)..repeat();

  @override
  void dispose() {
    _c.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final text = Theme.of(context).textTheme;
    final name = widget.regionName;
    final still = MediaQuery.disableAnimationsOf(context);
    return ColoredBox(
      color: AppColors.tealDeep,
      child: Stack(
        fit: StackFit.expand,
        children: [
          const ValleyScene(dim: true),
          AnimatedBuilder(
            animation: _c,
            builder: (_, __) => CustomPaint(painter: _TrailPainter(still ? 1 : _c.value)),
          ),
          SafeArea(
            child: Padding(
              padding: const EdgeInsets.fromLTRB(AppSpacing.xl, AppSpacing.xxxl * 2, AppSpacing.xl, 0),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Reveal(
                    child: Text(
                      name == null ? AppStrings.planTrip : AppStrings.buildingTrip(name),
                      style: text.displayLarge?.copyWith(color: AppColors.white),
                    ),
                  ),
                  AppSpacing.gapMd,
                  Reveal(
                    index: 1,
                    child: Text(AppStrings.generating, style: text.bodyLarge?.copyWith(color: AppColors.white)),
                  ),
                ],
              ),
            ),
          ),
        ],
      ),
    );
  }
}

class _TrailPainter extends CustomPainter {
  const _TrailPainter(this.t);
  final double t;

  static const _dash = 2.0;
  static const _gap = 14.0;

  @override
  void paint(Canvas canvas, Size s) {
    final path = Path()
      ..moveTo(s.width * 0.14, s.height)
      ..cubicTo(s.width * 0.34, s.height * 0.92, s.width * 0.2, s.height * 0.86, s.width * 0.42, s.height * 0.82)
      ..cubicTo(s.width * 0.62, s.height * 0.78, s.width * 0.6, s.height * 0.7, s.width * 0.66, s.height * 0.62);
    final paint = Paint()
      ..color = AppColors.marigold
      ..style = PaintingStyle.stroke
      ..strokeWidth = 5
      ..strokeCap = StrokeCap.round;
    for (final PathMetric m in path.computeMetrics()) {
      final end = m.length * t;
      for (var d = 0.0; d < end; d += _dash + _gap) {
        canvas.drawPath(m.extractPath(d, d + _dash), paint);
      }
    }
  }

  @override
  bool shouldRepaint(_TrailPainter o) => o.t != t;
}
