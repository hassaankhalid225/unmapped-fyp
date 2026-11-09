import 'package:flutter/material.dart';
import 'package:url_launcher/url_launcher.dart';

import '../../../../core/constants/app_constants.dart';
import '../../../../core/constants/app_strings.dart';
import '../../../../core/theme/app_colors.dart';
import '../../../../core/theme/app_spacing.dart';
import '../../../../core/widgets/controls.dart';
import '../../../../core/widgets/motion.dart';

/// Bundled in the app so it works with no signal.
class EmergencyScreen extends StatelessWidget {
  const EmergencyScreen({super.key});

  @override
  Widget build(BuildContext context) {
    final text = Theme.of(context).textTheme;
    return Scaffold(
      body: SafeArea(
        child: ListView(
          padding: const EdgeInsets.all(AppSpacing.lg),
          children: [
            const Align(alignment: Alignment.centerLeft, child: RoundBackButton()),
            AppSpacing.gapMd,
            Reveal(child: Text(AppStrings.emergency, style: text.displayMedium)),
            AppSpacing.gapXs,
            Reveal(
              index: 1,
              child: Text(AppStrings.emergencyBody, style: text.bodyLarge?.copyWith(color: AppColors.muted)),
            ),
            AppSpacing.gapLg,
            for (final (i, (name, number)) in AppConstants.emergencyContacts.indexed)
              Reveal(
                index: 2 + i,
                child: Padding(
                  padding: const EdgeInsets.only(bottom: AppSpacing.sm),
                  child: Pressable(
                    label: AppStrings.call(name),
                    onTap: () => launchUrl(Uri(scheme: 'tel', path: number)),
                    child: Container(
                      padding: const EdgeInsets.all(AppSpacing.md),
                      decoration: BoxDecoration(color: AppColors.white, borderRadius: AppRadius.card),
                      child: Row(
                        children: [
                          Expanded(child: Text(name, style: text.titleMedium)),
                          Text(number, style: text.headlineMedium),
                          AppSpacing.gapSm,
                          const Icon(Icons.call_rounded, color: AppColors.teal),
                        ],
                      ),
                    ),
                  ),
                ),
              ),
          ],
        ),
      ),
    );
  }
}
