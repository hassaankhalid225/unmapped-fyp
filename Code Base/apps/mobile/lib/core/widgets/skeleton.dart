import 'package:flutter/material.dart';

import '../theme/app_colors.dart';
import '../theme/app_motion.dart';

/// Soft shimmer block, shown in place of content that is still arriving.
class Skeleton extends StatefulWidget {
  const Skeleton({super.key, this.height, this.width});
  final double? height;
  final double? width;

  @override
  State<Skeleton> createState() => _SkeletonState();
}

class _SkeletonState extends State<Skeleton> with SingleTickerProviderStateMixin {
  static const _sweep = 2.0;
  static const _band = 1.0;

  late final AnimationController _c = AnimationController(vsync: this, duration: AppMotion.shimmer)..repeat();

  @override
  void dispose() {
    _c.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    if (MediaQuery.disableAnimationsOf(context)) {
      return Container(height: widget.height, width: widget.width, color: AppColors.tealMist);
    }
    return AnimatedBuilder(
      animation: _c,
      builder: (_, __) {
        final x = -_band - _band + _c.value * (_sweep + _band + _band);
        return Container(
          height: widget.height,
          width: widget.width,
          decoration: BoxDecoration(
            gradient: LinearGradient(
              begin: Alignment(x - _band, 0),
              end: Alignment(x + _band, 0),
              colors: const [AppColors.tealMist, AppColors.snow, AppColors.tealMist],
            ),
          ),
        );
      },
    );
  }
}
