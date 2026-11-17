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
                  Reveal(
                    child: Container(
                      width: 96,
                      height: 96,
                      padding: const EdgeInsets.all(14),
                      decoration: BoxDecoration(
                        color: AppColors.white.withValues(alpha: 0.15),
                        shape: BoxShape.circle,
                        border: Border.all(color: AppColors.white.withValues(alpha: 0.3), width: 1.5),
                        boxShadow: const [
                          BoxShadow(
                            color: Color(0x33000000),
                            blurRadius: 20,
                            offset: Offset(0, 8),
                          ),
                        ],
                      ),
                      child: Image.asset('assets/icons/logo_mark.png'),
                    ),
                  ),
                  AppSpacing.gapLg,
                  Reveal(index: 1, child: Text(AppConstants.appName, style: text.displayLarge?.copyWith(color: AppColors.white))),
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
