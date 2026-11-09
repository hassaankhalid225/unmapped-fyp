import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../../../core/constants/app_strings.dart';
import '../../../../core/dummy/dummy_data.dart';
import '../../../../core/theme/app_colors.dart';
import '../../../../core/theme/app_spacing.dart';
import '../../../../core/utils/formatters.dart';
import '../../../../core/widgets/controls.dart';
import '../../../../core/widgets/primary_button.dart';
import '../../../../shared/models/json.dart';
import '../../../account/data/user_data.dart';

/// A profile with big initials and a price calculator docked at the bottom.
class GuideDetailScreen extends ConsumerStatefulWidget {
  const GuideDetailScreen({super.key, required this.guideId});
  final String guideId;

  @override
  ConsumerState<GuideDetailScreen> createState() => _GuideDetailScreenState();
}

class _GuideDetailScreenState extends ConsumerState<GuideDetailScreen> {
  static const _initialsSize = 110.0;
  static const _maxDays = 14;
  int _days = 2;

  @override
  Widget build(BuildContext context) {
    final text = Theme.of(context).textTheme;
    final g = ref.watch(dummyDataProvider).guide(widget.guideId);
    final asked = ref.watch(userDataProvider).ids(UserKeys.guideRequests).contains(widget.guideId);
    final initials = g.str('name').split(' ').take(2).map((w) => w[0]).join();
    final languages = (g['languages'] as List<dynamic>).cast<String>();

    return Scaffold(
      body: SafeArea(
        child: Column(
          children: [
            Expanded(
              child: ListView(
                padding: const EdgeInsets.all(AppSpacing.lg),
                children: [
                  const Align(alignment: Alignment.centerLeft, child: RoundBackButton()),
                  Text(initials, style: text.displayLarge?.copyWith(fontSize: _initialsSize, color: AppColors.tealMist)),
                  Text(g.str('name'), style: text.displayMedium),
                  Text(AppStrings.yearsTrips(g.integer('years'), g.integer('trips')), style: text.titleMedium?.copyWith(color: AppColors.teal)),
                  AppSpacing.gapMd,
                  Text(g.str('bio'), style: text.bodyLarge),
                  AppSpacing.gapLg,
                  Text(AppStrings.speaks, style: text.titleSmall),
                  AppSpacing.gapXs,
                  Wrap(spacing: AppSpacing.xs, children: [for (final l in languages) TagLabel(text: l)]),
                ],
              ),
            ),
            DecoratedBox(
              decoration: sheetDecoration(),
              child: Padding(
                padding: const EdgeInsets.all(AppSpacing.lg),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.stretch,
                  children: [
                    Row(
                      children: [
                        Expanded(child: Text(AppStrings.howManyGuideDays, style: text.titleMedium)),
                        IconButton(
                          tooltip: AppStrings.back,
                          onPressed: _days > 1 ? () => setState(() => _days--) : null,
                          icon: const Icon(Icons.remove_circle_outline_rounded),
                        ),
                        Text('$_days', style: text.headlineSmall),
                        IconButton(
                          tooltip: AppStrings.continueLabel,
                          onPressed: _days < _maxDays ? () => setState(() => _days++) : null,
                          icon: const Icon(Icons.add_circle_outline_rounded),
                        ),
                      ],
                    ),
                    Text(
                      '${AppStrings.estimated}: ${Fmt.pkr(_days * g.integer('price_pkr_day'))}',
                      style: text.headlineSmall?.copyWith(color: AppColors.teal),
                    ),
                    AppSpacing.gapSm,
                    PrimaryButton(
                      accent: true,
                      label: asked ? AppStrings.requested : AppStrings.requestGuide,
                      onPressed: asked
                          ? null
                          : () {
                              ref.read(userDataProvider.notifier).addId(UserKeys.guideRequests, widget.guideId);
                              showSnack(context, AppStrings.requestedBody);
                            },
                    ),
                  ],
                ),
              ),
            ),
          ],
        ),
      ),
    );
  }
}
