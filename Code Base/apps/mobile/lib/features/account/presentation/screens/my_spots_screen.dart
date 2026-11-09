import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../../../../core/constants/app_strings.dart';
import '../../../../core/router/route_names.dart';
import '../../../../core/theme/app_colors.dart';
import '../../../../core/theme/app_spacing.dart';
import '../../../../core/widgets/controls.dart';
import '../../../../core/widgets/motion.dart';
import '../../../../core/widgets/primary_button.dart';
import '../../../../core/widgets/state_views.dart';
import '../../../../shared/models/json.dart';
import '../../data/user_data.dart';

/// Parcel-tracking style: each spot shows how far along its review is.
class MySpotsScreen extends ConsumerWidget {
  const MySpotsScreen({super.key});

  static const _stages = [AppStrings.stageSent, AppStrings.stageChecking, AppStrings.stageLive];
  static const _checkingAfter = Duration(minutes: 1);
  static const _node = 14.0;

  int _stage(Json spot) => DateTime.now().difference(spot.date('at')) > _checkingAfter ? 1 : 0;

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final text = Theme.of(context).textTheme;
    final spots = ref.watch(userDataProvider).items(UserKeys.submissions);

    Widget tracker(int at) => Row(
          children: [
            for (final (i, label) in _stages.indexed) ...[
              Column(
                children: [
                  Container(
                    width: _node,
                    height: _node,
                    decoration: BoxDecoration(
                      shape: BoxShape.circle,
                      color: i <= at ? AppColors.teal : AppColors.contour,
                    ),
                  ),
                  const SizedBox(height: AppSpacing.xxs),
                  Text(label, style: text.labelSmall),
                ],
              ),
              if (i < _stages.length - 1)
                Expanded(
                  child: Container(
                    height: 3,
                    margin: const EdgeInsets.only(bottom: AppSpacing.md),
                    color: i < at ? AppColors.teal : AppColors.contour,
                  ),
                ),
            ],
          ],
        );

    return Scaffold(
      body: SafeArea(
        child: ListView(
          padding: const EdgeInsets.all(AppSpacing.lg),
          children: [
            const Align(alignment: Alignment.centerLeft, child: RoundBackButton()),
            AppSpacing.gapSm,
            Text(AppStrings.mySpots, style: text.displaySmall),
            AppSpacing.gapLg,
            if (spots.isEmpty) ...[
              const EmptyView(message: AppStrings.mySpotsEmpty, icon: Icons.add_location_alt_outlined),
              PrimaryButton(accent: true, label: AppStrings.addSpot, onPressed: () => context.push(Routes.submitSpot)),
            ],
            for (final (i, s) in spots.indexed)
              Reveal(
                index: i,
                child: Container(
                  margin: const EdgeInsets.only(bottom: AppSpacing.sm),
                  padding: const EdgeInsets.all(AppSpacing.md),
                  decoration: BoxDecoration(color: AppColors.white, borderRadius: AppRadius.card),
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text(s.str('name'), style: text.titleLarge),
                      Text('${s.str('type')}, ${s.str('region')}', style: text.bodySmall),
                      AppSpacing.gapMd,
                      tracker(_stage(s)),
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
