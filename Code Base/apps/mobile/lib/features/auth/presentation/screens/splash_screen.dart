import 'package:flutter/material.dart';

import '../../../../core/constants/app_constants.dart';
import '../../../../core/theme/app_colors.dart';
import '../../../../core/theme/app_spacing.dart';
import '../../../../core/widgets/motion.dart';
import '../../../../core/widgets/valley_scene.dart';

/// Shown while AuthController restores the session; the router redirects away.
class SplashScreen extends StatelessWidget {
  const SplashScreen({super.key});

  @override
  Widget build(BuildContext context) {
    final text = Theme.of(context).textTheme;
    return Scaffold(
      body: Stack(
        fit: StackFit.expand,
        children: [
          const AnimatedValleyScene(scrim: SceneScrim.top),
          SafeArea(
            child: Padding(
              padding: const EdgeInsets.only(top: AppSpacing.xxxl * 2),
              child: Column(
                children: [
                  Reveal(child: Text(AppConstants.appName, style: text.displayLarge?.copyWith(color: AppColors.white))),
                  AppSpacing.gapXs,
                  Reveal(
                    index: 2,
                    child: Text(AppConstants.tagline, style: text.titleMedium?.copyWith(color: AppColors.white)),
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
