import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../../../../core/constants/app_constants.dart';
import '../../../../core/constants/app_strings.dart';
import '../../../../core/router/route_names.dart';
import '../../../../core/storage/local_cache.dart';
import '../../../../core/theme/app_colors.dart';
import '../../../../core/theme/app_spacing.dart';
import '../../../../core/widgets/controls.dart';
import '../../../../core/widgets/motion.dart';
import '../../../auth/presentation/providers/auth_controller.dart';
import '../../../places/data/places_repository.dart';
import '../../../trips/presentation/providers/trips_providers.dart';

class ProfileScreen extends ConsumerStatefulWidget {
  const ProfileScreen({super.key});

  @override
  ConsumerState<ProfileScreen> createState() => _ProfileScreenState();
}

class _ProfileScreenState extends ConsumerState<ProfileScreen> {
  void _sync() {
    final n = ref.read(placesRepositoryProvider).flushQueue();
    setState(() {});
    showSnack(context, AppStrings.synced(n));
  }

  void _showCredits() => showModalBottomSheet<void>(
        context: context,
        builder: (c) {
          final text = Theme.of(c).textTheme;
          return SafeArea(
            child: Padding(
              padding: const EdgeInsets.fromLTRB(AppSpacing.lg, 0, AppSpacing.lg, AppSpacing.lg),
              child: Column(
                mainAxisSize: MainAxisSize.min,
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(AppStrings.photoCredits, style: text.displaySmall),
                  AppSpacing.gapSm,
                  for (final (place, author) in AppConstants.scenePhotoCredits)
                    Padding(
                      padding: const EdgeInsets.only(bottom: AppSpacing.xs),
                      child: Text('$place: $author', style: text.bodyLarge),
                    ),
                  AppSpacing.gapXs,
                  Text(AppConstants.photoLicense, style: text.bodySmall),
                ],
              ),
            ),
          );
        },
      );

  Future<void> _deleteAccount() async {
    final yes = await confirmDestructive(
      context,
      title: AppStrings.deleteAccount,
      body: AppStrings.deleteAccountBody,
      action: AppStrings.delete,
    );
    if (yes) ref.read(authControllerProvider.notifier).deleteAccount();
  }

  @override
  Widget build(BuildContext context) {
    final user = ref.watch(authControllerProvider).user;
    final cache = ref.watch(localCacheProvider);
    final trips = ref.watch(myTripsProvider);
    final waiting = cache.pendingJobs.length;
    final text = Theme.of(context).textTheme;
    final name = user?.fullName ?? '';
    final initial = name.isEmpty ? '' : name[0].toUpperCase();

    Widget row(String label, VoidCallback onTap, {Widget? trailing}) => InkWell(
          onTap: onTap,
          child: SizedBox(
            height: AppSizes.buttonHeight,
            child: Padding(
              padding: const EdgeInsets.symmetric(horizontal: AppSpacing.md),
              child: Row(children: [Expanded(child: Text(label, style: text.titleMedium)), if (trailing != null) trailing]),
            ),
          ),
        );
    const chevron = Icon(Icons.chevron_right_rounded, color: AppColors.muted);

    return Scaffold(
      body: ListView(
        padding: const EdgeInsets.only(bottom: AppSizes.navClearance),
        children: [
          Container(
            color: AppColors.teal,
            padding: EdgeInsets.fromLTRB(
              AppSpacing.lg,
              MediaQuery.paddingOf(context).top + AppSpacing.lg,
              AppSpacing.lg,
              AppSpacing.xl,
            ),
            child: Reveal(
              child: Row(
                children: [
                  CircleAvatar(
                    radius: 33,
                    backgroundColor: AppColors.marigold,
                    backgroundImage: user?.avatarUrl == null ? null : NetworkImage(user!.avatarUrl!),
                    child: user?.avatarUrl == null ? Text(initial, style: text.displaySmall) : null,
                  ),
                  AppSpacing.gapMd,
                  Expanded(
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Text(name, style: text.displaySmall?.copyWith(color: AppColors.white)),
                        Text(user?.email ?? '', style: text.bodyMedium?.copyWith(color: AppColors.white)),
                      ],
                    ),
                  ),
                ],
              ),
            ),
          ),
          Padding(
            padding: const EdgeInsets.fromLTRB(AppSpacing.lg, AppSpacing.md, AppSpacing.lg, 0),
            child: Reveal(
              index: 1,
              child: Row(
                children: [
                  _Stat(value: '${trips.length}', label: AppStrings.trips),
                  AppSpacing.gapXs,
                  _Stat(value: '${cache.offlineTripIds.length}', label: AppStrings.savedOffline),
                  AppSpacing.gapXs,
                  _Stat(value: '$waiting', label: AppStrings.waitingSync),
                ],
              ),
            ),
          ),
          Padding(
            padding: const EdgeInsets.fromLTRB(AppSpacing.lg, AppSpacing.md, AppSpacing.lg, 0),
            child: Reveal(
              index: 2,
              child: Card(
                clipBehavior: Clip.antiAlias,
                child: Column(
                  children: [
                    row(AppStrings.editProfile, () => context.push(Routes.editProfile), trailing: chevron),
                    const Divider(height: 1),
                    row(AppStrings.preferences, () => context.push(Routes.preferences), trailing: chevron),
                    const Divider(height: 1),
                    row(AppStrings.savedPlaces, () => context.push(Routes.saved), trailing: chevron),
                    const Divider(height: 1),
                    row(AppStrings.visited, () => context.push(Routes.visited), trailing: chevron),
                    const Divider(height: 1),
                    row(AppStrings.album, () => context.push(Routes.album), trailing: chevron),
                    const Divider(height: 1),
                    row(AppStrings.offlineTrips, () => context.push(Routes.offlineTrips), trailing: chevron),
                    const Divider(height: 1),
                    row(AppStrings.mySpots, () => context.push(Routes.mySpots), trailing: chevron),
                    const Divider(height: 1),
                    row(AppStrings.addSpot, () => context.push(Routes.submitSpot), trailing: chevron),
                    const Divider(height: 1),
                    row(
                      AppStrings.syncCheckins,
                      _sync,
                      trailing: waiting == 0
                          ? null
                          : TagLabel(
                              text: AppStrings.waiting(waiting),
                              color: AppColors.marigold,
                              ink: AppColors.ink,
                            ),
                    ),
                    const Divider(height: 1),
                    row(AppStrings.emergency, () => context.push(Routes.emergency), trailing: chevron),
                    const Divider(height: 1),
                    row(AppStrings.photoCredits, _showCredits, trailing: chevron),
                    const Divider(height: 1),
                    row(AppStrings.settings, () => context.push(Routes.settings), trailing: chevron),
                    const Divider(height: 1),
                    row(AppStrings.help, () => context.push(Routes.help), trailing: chevron),
                  ],
                ),
              ),
            ),
          ),
          Padding(
            padding: AppSpacing.screenPadding,
            child: Reveal(
              index: 3,
              child: Row(
                mainAxisAlignment: MainAxisAlignment.spaceBetween,
                children: [
                  TextButton(
                    style: TextButton.styleFrom(foregroundColor: AppColors.ink),
                    onPressed: () => ref.read(authControllerProvider.notifier).logout(),
                    child: const Text(AppStrings.logout),
                  ),
                  if (user != null && !AppConstants.staffRoles.contains(user.role))
                    TextButton(
                      style: TextButton.styleFrom(foregroundColor: AppColors.dangerText),
                      onPressed: _deleteAccount,
                      child: const Text(AppStrings.deleteAccount),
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

class _Stat extends StatelessWidget {
  const _Stat({required this.value, required this.label});
  final String value, label;

  @override
  Widget build(BuildContext context) {
    final text = Theme.of(context).textTheme;
    return Expanded(
      child: Container(
        padding: const EdgeInsets.all(AppSpacing.sm),
        decoration: BoxDecoration(color: AppColors.white, borderRadius: AppRadius.card),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [Text(value, style: text.headlineMedium), Text(label, style: text.bodySmall)],
        ),
      ),
    );
  }
}
