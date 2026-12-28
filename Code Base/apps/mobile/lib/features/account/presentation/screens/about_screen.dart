import 'package:flutter/material.dart';

import '../../../../core/constants/app_constants.dart';
import '../../../../core/constants/app_strings.dart';
import '../../../../core/theme/app_colors.dart';
import '../../../../core/theme/app_spacing.dart';
import '../../../../core/widgets/controls.dart';
import '../../../../core/widgets/valley_scene.dart';

/// A full-bleed photo with the name on it and a short credits card.
class AboutScreen extends StatelessWidget {
  const AboutScreen({super.key});

  static const _version = '0.2.0';

  @override
  Widget build(BuildContext context) {
    final text = Theme.of(context).textTheme;
    Widget row(String label, String value) => Padding(
          padding: const EdgeInsets.symmetric(vertical: AppSpacing.xxs),
          child: Row(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              SizedBox(width: 90, child: Text(label, style: text.bodySmall)),
              Expanded(child: Text(value, style: text.titleSmall)),
            ],
          ),
        );

    return Scaffold(
      body: Stack(
        fit: StackFit.expand,
        children: [
          const ValleyScene(kind: SceneKind.lake, scrim: SceneScrim.bottom),
          SafeArea(
            child: Padding(
              padding: const EdgeInsets.all(AppSpacing.lg),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  const RoundBackButton(),
                  const Spacer(),
                  Text(AppConstants.appName, style: text.displayLarge?.copyWith(color: AppColors.white)),
                  Text(AppStrings.aboutBody, style: text.bodyLarge?.copyWith(color: AppColors.white)),
                  AppSpacing.gapLg,
                  Container(
                    padding: const EdgeInsets.all(AppSpacing.md),
                    decoration: BoxDecoration(color: AppColors.white, borderRadius: AppRadius.card),
                    child: Column(
                      children: [
                        row(AppStrings.version, _version),
                        row(AppStrings.mapsBy, AppStrings.mapsByValue),
                        row(AppStrings.weatherBy, AppStrings.weatherByValue),
                      ],
                    ),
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
