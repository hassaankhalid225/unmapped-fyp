import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:url_launcher/url_launcher.dart';

import '../../../../core/constants/app_constants.dart';
import '../../../../core/constants/app_strings.dart';
import '../../../../core/content/reference_content.dart';
import '../../../../core/theme/app_colors.dart';
import '../../../../core/theme/app_spacing.dart';
import '../../../../core/widgets/controls.dart';
import '../../../../core/widgets/primary_button.dart';
import '../../../../shared/models/json.dart';

/// Accordion questions, ending in a marigold card to reach a person.
class HelpScreen extends ConsumerWidget {
  const HelpScreen({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final text = Theme.of(context).textTheme;
    return Scaffold(
      body: SafeArea(
        child: ListView(
          padding: const EdgeInsets.all(AppSpacing.lg),
          children: [
            const Align(alignment: Alignment.centerLeft, child: RoundBackButton()),
            AppSpacing.gapSm,
            Text(AppStrings.help, style: text.displaySmall),
            AppSpacing.gapMd,
            for (final Json f in ref.watch(referenceContentProvider).faq)
              ExpansionTile(
                tilePadding: EdgeInsets.zero,
                shape: const Border(),
                iconColor: AppColors.teal,
                title: Text(f.str('q'), style: text.titleMedium),
                expandedAlignment: Alignment.centerLeft,
                childrenPadding: const EdgeInsets.only(bottom: AppSpacing.md),
                children: [Text(f.str('a'), style: text.bodyLarge?.copyWith(color: AppColors.muted))],
              ),
            AppSpacing.gapLg,
            Container(
              padding: const EdgeInsets.all(AppSpacing.lg),
              decoration: BoxDecoration(color: AppColors.marigold, borderRadius: AppRadius.card),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.stretch,
                children: [
                  Text(AppStrings.stillStuck, style: text.headlineSmall),
                  Text(AppStrings.stillStuckBody, style: text.bodyMedium),
                  AppSpacing.gapMd,
                  PrimaryButton(
                    label: AppStrings.emailUs,
                    onPressed: () => launchUrl(Uri(scheme: 'mailto', path: AppConstants.supportEmail)),
                  ),
                ],
              ),
            ),
          ],
        ),
      ),
    );
  }
}
