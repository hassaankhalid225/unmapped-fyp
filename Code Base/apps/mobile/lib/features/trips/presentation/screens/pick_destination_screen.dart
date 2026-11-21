import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../../../../core/constants/app_strings.dart';
import '../../../../core/theme/app_colors.dart';
import '../../../../core/theme/app_spacing.dart';
import '../../../../core/widgets/controls.dart';
import '../../../../core/widgets/state_views.dart';
import '../../../../core/widgets/valley_scene.dart';
import '../../../places/presentation/providers/places_providers.dart';
import '../../data/trip_models.dart';
import '../providers/trips_providers.dart';

/// The regions the server planner covers (GET /regions). Trips can only be planned for these,
/// because every stop must be a verified place the server knows (AGENTS.md §2.1, §2.5).
class PickDestinationScreen extends ConsumerStatefulWidget {
  const PickDestinationScreen({super.key});

  @override
  ConsumerState<PickDestinationScreen> createState() => _PickDestinationScreenState();
}

class _PickDestinationScreenState extends ConsumerState<PickDestinationScreen> {
  static const _bannerHeight = 112.0;
  final _q = TextEditingController();

  @override
  void dispose() {
    _q.dispose();
    super.dispose();
  }

  void _choose(Region region) {
    ref.read(planFormProvider.notifier).update((f) => f.copyWith(region: region));
    context.pop();
  }

  @override
  Widget build(BuildContext context) {
    final text = Theme.of(context).textTheme;
    final term = _q.text.trim().toLowerCase();

    return Scaffold(
      body: SafeArea(
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Padding(
              padding: const EdgeInsets.fromLTRB(AppSpacing.md, AppSpacing.sm, AppSpacing.lg, AppSpacing.sm),
              child: Row(
                children: [
                  const RoundBackButton(),
                  AppSpacing.gapXs,
                  Expanded(
                    child: TextField(
                      controller: _q,
                      autofocus: true,
                      onChanged: (_) => setState(() {}),
                      decoration: const InputDecoration(hintText: AppStrings.destinationHint),
                    ),
                  ),
                ],
              ),
            ),
            Padding(
              padding: AppSpacing.screenPadding,
              child: Text(AppStrings.plannerRegionsHint, style: text.bodySmall?.copyWith(color: AppColors.muted)),
            ),
            AppSpacing.gapSm,
            Expanded(
              child: AsyncValueView(
                value: ref.watch(regionsProvider),
                onRetry: () => ref.invalidate(regionsProvider),
                data: (regions) {
                  final valleys = regions.where((r) => r.name.toLowerCase().contains(term)).toList();
                  if (valleys.isEmpty) return const EmptyView(message: AppStrings.noResults, icon: Icons.search_off_rounded);
                  return ListView(
                    padding: AppSpacing.screenPadding,
                    children: [
                      for (final r in valleys)
                        Padding(
                          padding: const EdgeInsets.only(bottom: AppSpacing.sm),
                          child: InkWell(
                            onTap: () => _choose(r),
                            child: ClipRRect(
                              borderRadius: AppRadius.card,
                              child: SizedBox(
                                height: _bannerHeight,
                                child: Stack(
                                  fit: StackFit.expand,
                                  children: [
                                    ValleyScene(kind: SceneKind.forText(r.slug), scrim: SceneScrim.bottom),
                                    Positioned(
                                      left: AppSpacing.md,
                                      bottom: AppSpacing.sm,
                                      child: Text(r.name, style: text.headlineSmall?.copyWith(color: AppColors.white)),
                                    ),
                                  ],
                                ),
                              ),
                            ),
                          ),
                        ),
                    ],
                  );
                },
              ),
            ),
          ],
        ),
      ),
    );
  }
}
