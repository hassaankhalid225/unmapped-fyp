import 'package:flutter/material.dart';

import '../../../../core/constants/app_strings.dart';
import '../../../../core/theme/app_colors.dart';
import '../../../../core/theme/app_spacing.dart';

/// A reading page with two tabs and numbered clauses.
class LegalScreen extends StatelessWidget {
  const LegalScreen({super.key});

  @override
  Widget build(BuildContext context) {
    final text = Theme.of(context).textTheme;
    Widget clauses(List<(String, String)> items) => ListView(
          padding: const EdgeInsets.all(AppSpacing.lg),
          children: [
            for (final (i, (title, body)) in items.indexed)
              Padding(
                padding: const EdgeInsets.only(bottom: AppSpacing.lg),
                child: Row(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    SizedBox(
                      width: AppSpacing.xl,
                      child: Text('${i + 1}', style: text.titleMedium?.copyWith(color: AppColors.teal)),
                    ),
                    Expanded(
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [Text(title, style: text.titleMedium), Text(body, style: text.bodyLarge)],
                      ),
                    ),
                  ],
                ),
              ),
          ],
        );

    return DefaultTabController(
      length: 2,
      child: Scaffold(
        appBar: AppBar(
          title: const Text(AppStrings.legal),
          backgroundColor: AppColors.snow,
          bottom: const TabBar(
            labelColor: AppColors.teal,
            indicatorColor: AppColors.marigold,
            tabs: [Tab(text: AppStrings.privacy), Tab(text: AppStrings.terms)],
          ),
        ),
        body: TabBarView(children: [clauses(AppStrings.privacyText), clauses(AppStrings.termsText)]),
      ),
    );
  }
}
