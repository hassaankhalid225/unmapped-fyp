import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../../../../core/constants/app_strings.dart';
import '../../../../core/router/route_names.dart';
import '../../../../core/theme/app_colors.dart';
import '../../../../core/theme/app_spacing.dart';
import '../../../../core/utils/formatters.dart';
import '../../../../core/widgets/controls.dart';
import '../../../../core/widgets/state_views.dart';
import '../../../trips/data/trips_repository.dart';
import '../../../trips/presentation/providers/trips_providers.dart';

/// A compact manager: one status banner and tight rows with a remove action.
/// Reads only from Hive, so it works with no signal.
class OfflineTripsScreen extends ConsumerWidget {
  const OfflineTripsScreen({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final text = Theme.of(context).textTheme;
    final saved = ref.watch(offlineTripsProvider);

    return Scaffold(
      body: SafeArea(
        child: Column(
          children: [
            Container(
              width: double.infinity,
              margin: const EdgeInsets.all(AppSpacing.md),
              padding: const EdgeInsets.all(AppSpacing.md),
              decoration: BoxDecoration(color: AppColors.ink, borderRadius: AppRadius.card),
              child: Row(
                children: [
                  const RoundBackButton(),
                  AppSpacing.gapMd,
                  Expanded(
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Text(AppStrings.offlineCount(saved.length), style: text.headlineSmall?.copyWith(color: AppColors.white)),
                        Text(AppStrings.offlineHint, style: text.bodySmall?.copyWith(color: AppColors.white)),
                      ],
                    ),
                  ),
                  const Icon(Icons.offline_pin_rounded, color: AppColors.marigold, size: 34),
                ],
              ),
            ),
            Expanded(
              child: saved.isEmpty
                  ? const EmptyView(message: AppStrings.offlineEmpty, icon: Icons.cloud_download_outlined)
                  : ListView.separated(
                      itemCount: saved.length,
                      separatorBuilder: (_, __) => const Divider(height: 1),
                      itemBuilder: (_, i) => ListTile(
                        title: Text(saved[i].title, style: text.titleMedium),
                        subtitle: Text(Fmt.dayDate(saved[i].startDate), style: text.bodySmall),
                        onTap: () => context.push(Routes.trip(saved[i].id)),
                        trailing: TextButton(
                          style: TextButton.styleFrom(foregroundColor: AppColors.dangerText),
                          onPressed: () => ref.read(tripsRepositoryProvider).removeOffline(saved[i].id),
                          child: const Text(AppStrings.remove),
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
