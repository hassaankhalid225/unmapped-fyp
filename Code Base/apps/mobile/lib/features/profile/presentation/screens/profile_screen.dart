import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../../../../core/constants/app_constants.dart';
import '../../../../core/constants/app_strings.dart';
import '../../../../core/router/route_names.dart';
import '../../../../core/network/api_exception.dart';
import '../../../../core/theme/app_colors.dart';
import '../../../../core/theme/app_spacing.dart';
import '../../../../core/theme/app_typography.dart';
import '../../../../core/widgets/controls.dart';
import '../../../../core/widgets/motion.dart';
import '../../../auth/presentation/providers/auth_controller.dart';
import '../../../places/data/places_repository.dart';
import '../../../places/presentation/providers/places_providers.dart';
import '../../../trips/presentation/providers/trips_providers.dart';
import '../../../../core/theme/app_overlay.dart';

class ProfileScreen extends ConsumerStatefulWidget {
  const ProfileScreen({super.key});

  @override
  ConsumerState<ProfileScreen> createState() => _ProfileScreenState();
}

class _ProfileScreenState extends ConsumerState<ProfileScreen> {
  bool _syncing = false;

  /// Sends queued offline check-ins and reviews now.
  Future<void> _sync() async {
    if (_syncing) return;
    setState(() => _syncing = true);
    try {
      final n = await ref.read(placesRepositoryProvider).flushQueue();
      if (n > 0) ref.invalidate(passportProvider);
      if (!mounted) return;
      final left = ref.read(pendingSyncCountProvider);
      showSnack(context, left > 0 && n == 0 ? AppStrings.stillOffline : AppStrings.synced(n));
    } finally {
      if (mounted) setState(() => _syncing = false);
    }
  }

  Future<void> _run(Future<void> Function() action) async {
    try {
      await action();
    } on ApiException catch (e) {
      if (mounted) showSnack(context, e.message);
    }
  }

  void _showCredits() => showModalBottomSheet<void>(
        context: context,
        shape: RoundedRectangleBorder(borderRadius: AppRadius.card),
        builder: (c) {
          final text = Theme.of(c).textTheme;
          return SafeArea(
            child: Padding(
              padding: const EdgeInsets.fromLTRB(AppSpacing.lg, AppSpacing.md, AppSpacing.lg, AppSpacing.lg),
              child: Column(
                mainAxisSize: MainAxisSize.min,
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(AppStrings.photoCredits, style: AppTypography.serif(size: 22, color: AppColors.ink)),
                  AppSpacing.gapSm,
                  for (final (place, author) in AppConstants.scenePhotoCredits)
                    Padding(
                      padding: const EdgeInsets.only(bottom: AppSpacing.xs),
                      child: Text('$place: $author', style: text.bodyMedium),
                    ),
                  AppSpacing.gapXs,
                  Text(AppConstants.photoLicense, style: text.bodySmall?.copyWith(color: AppColors.muted)),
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
    if (yes) await _run(ref.read(authControllerProvider.notifier).deleteAccount);
  }

  @override
  Widget build(BuildContext context) {
    final user = ref.watch(authControllerProvider).user;
    final trips = ref.watch(myTripsProvider).valueOrNull ?? const [];
    final offlineCount = ref.watch(offlineTripIdsProvider).length;
    final passport = ref.watch(passportProvider).valueOrNull;
    final waiting = ref.watch(pendingSyncCountProvider);
    final name = user?.fullName ?? '';
    final email = user?.email ?? '';
    final initial = name.isNotEmpty ? name[0].toUpperCase() : '';
    final tier = passport?.tier ?? '';

    return Scaffold(
      backgroundColor: AppColors.snow,
      body: ListView(
        padding: const EdgeInsets.only(bottom: AppSizes.navClearance + AppSpacing.lg),
        children: [
          // Luxury Forest Green Passport Banner
          LightStatusBar(
              child: Container(
            decoration: const BoxDecoration(
              gradient: LinearGradient(
                begin: Alignment.topLeft,
                end: Alignment.bottomRight,
                colors: [
                  AppColors.forestGreenDark,
                  AppColors.forestGreen,
                  Color(0xFF2D6A4F),
                ],
              ),
            ),
            padding: EdgeInsets.fromLTRB(
              AppSpacing.lg,
              MediaQuery.paddingOf(context).top + AppSpacing.lg,
              AppSpacing.lg,
              AppSpacing.xl,
            ),
            child: Reveal(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Row(
                    children: [
                      // Avatar with Gold Ring
                      Container(
                        padding: const EdgeInsets.all(3),
                        decoration: BoxDecoration(
                          shape: BoxShape.circle,
                          border: Border.all(color: AppColors.marigold, width: 2),
                        ),
                        child: CircleAvatar(
                          radius: 34,
                          backgroundColor: AppColors.forestGreenLight,
                          backgroundImage: user?.avatarUrl == null ? null : NetworkImage(user!.avatarUrl!),
                          child: user?.avatarUrl == null
                              ? Text(
                                  initial,
                                  style: const TextStyle(
                                    fontSize: 26,
                                    fontWeight: FontWeight.w700,
                                    color: AppColors.white,
                                  ),
                                )
                              : null,
                        ),
                      ),
                      AppSpacing.gapMd,
                      Expanded(
                        child: Column(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: [
                            Text(
                              name,
                              style: AppTypography.serif(
                                size: 24,
                                weight: FontWeight.w700,
                                color: AppColors.white,
                              ),
                            ),
                            AppSpacing.gapXs,
                            Text(
                              email,
                              style: const TextStyle(
                                fontSize: 13,
                                color: Color(0xCCFFFFFF),
                              ),
                            ),
                            AppSpacing.gapXs,
                            // Tier Badge
                            Container(
                              padding: const EdgeInsets.symmetric(horizontal: 9, vertical: 3),
                              decoration: BoxDecoration(
                                color: AppColors.marigold,
                                borderRadius: BorderRadius.circular(AppRadius.pill),
                              ),
                              child: Row(
                                mainAxisSize: MainAxisSize.min,
                                children: [
                                  const Icon(Icons.verified_rounded, size: 13, color: AppColors.ink),
                                  const SizedBox(width: 4),
                                  Text(
                                    tier.isEmpty ? AppStrings.explorer : tier,
                                    style: const TextStyle(
                                      fontSize: 10,
                                      fontWeight: FontWeight.w800,
                                      color: AppColors.ink,
                                      letterSpacing: 0.2,
                                    ),
                                  ),
                                ],
                              ),
                            ),
                          ],
                        ),
                      ),
                      IconButton(
                        tooltip: 'Edit Profile',
                        icon: Container(
                          padding: const EdgeInsets.all(7),
                          decoration: const BoxDecoration(
                            color: Color(0x26FFFFFF),
                            shape: BoxShape.circle,
                          ),
                          child: const Icon(Icons.edit_outlined, color: AppColors.white, size: 18),
                        ),
                        onPressed: () => context.push(Routes.editProfile),
                      ),
                    ],
                  ),
                ],
              ),
            ),
          )),

          // 3-Column Luxury Stats Row
          Padding(
            padding: const EdgeInsets.fromLTRB(AppSpacing.lg, AppSpacing.md, AppSpacing.lg, 0),
            child: Reveal(
              index: 1,
              child: Row(
                children: [
                  _LuxuryStat(
                    value: '${trips.length}',
                    label: 'Journeys',
                    icon: Icons.map_outlined,
                    color: AppColors.forestGreen,
                  ),
                  AppSpacing.gapSm,
                  _LuxuryStat(
                    value: '$offlineCount',
                    label: 'Offline Ready',
                    icon: Icons.offline_pin_outlined,
                    color: AppColors.forestGreenLight,
                  ),
                  AppSpacing.gapSm,
                  _LuxuryStat(
                    value: '${passport?.totalVisits ?? 0}',
                    label: AppStrings.stampsLabel,
                    icon: Icons.verified_outlined,
                    color: AppColors.marigold,
                  ),
                ],
              ),
            ),
          ),

          AppSpacing.gapMd,

          // SECTION 1: Traveler Toolkit
          const _SectionHeader(title: 'Traveler Toolkit 🎒', index: 2),
          Padding(
            padding: const EdgeInsets.symmetric(horizontal: AppSpacing.lg),
            child: _LuxuryCardGroup(
              children: [
                _LuxuryTile(
                  icon: Icons.offline_pin_rounded,
                  iconColor: AppColors.forestGreen,
                  title: 'Offline Journeys',
                  subtitle: '$offlineCount itineraries downloaded',
                  onTap: () => context.push(Routes.offlineTrips),
                ),
                _LuxuryTile(
                  icon: Icons.sync_rounded,
                  iconColor: waiting > 0 ? AppColors.marigold : AppColors.muted,
                  title: 'Sync Offline Check-ins',
                  subtitle: waiting == 0 ? AppStrings.allSynced : AppStrings.queuedItems(waiting),
                  trailing: waiting > 0
                      ? Container(
                          padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 3),
                          decoration: BoxDecoration(
                            color: AppColors.marigold,
                            borderRadius: BorderRadius.circular(AppRadius.pill),
                          ),
                          child: Text(
                            '$waiting Pending',
                            style: const TextStyle(fontSize: 10, fontWeight: FontWeight.w800, color: AppColors.ink),
                          ),
                        )
                      : null,
                  onTap: _sync,
                ),
                _LuxuryTile(
                  icon: Icons.photo_library_rounded,
                  iconColor: const Color(0xFF6366F1),
                  title: 'Expedition Album',
                  subtitle: 'Memory timeline of your mountain stops',
                  onTap: () => context.push(Routes.album),
                ),
              ],
            ),
          ),

          AppSpacing.gapMd,

          // SECTION 2: Places & Community
          const _SectionHeader(title: 'Places & Contributions 🗺️', index: 3),
          Padding(
            padding: const EdgeInsets.symmetric(horizontal: AppSpacing.lg),
            child: _LuxuryCardGroup(
              children: [
                _LuxuryTile(
                  icon: Icons.confirmation_number_rounded,
                  iconColor: AppColors.info,
                  title: AppStrings.myBookings,
                  subtitle: AppStrings.myBookingsHint,
                  onTap: () => context.push(Routes.bookings),
                ),
                _LuxuryTile(
                  icon: Icons.hiking_rounded,
                  iconColor: AppColors.forestGreen,
                  title: AppStrings.guidesTitle,
                  subtitle: AppStrings.guidesBody,
                  onTap: () => context.push(Routes.guides),
                ),
                _LuxuryTile(
                  icon: Icons.favorite_rounded,
                  iconColor: AppColors.coral,
                  title: 'Your Wishlist',
                  subtitle: 'Saved expeditions & hidden spots',
                  onTap: () => context.push(Routes.saved),
                ),
                _LuxuryTile(
                  icon: Icons.workspace_premium_rounded,
                  iconColor: AppColors.marigold,
                  title: 'Passport Stamps',
                  subtitle: 'Places you personally verified and checked in',
                  onTap: () => context.push(Routes.visited),
                ),
                _LuxuryTile(
                  icon: Icons.military_tech_rounded,
                  iconColor: AppColors.marigold,
                  title: AppStrings.achievements,
                  subtitle: AppStrings.achievementsBody,
                  onTap: () => context.push(Routes.achievements),
                ),
                _LuxuryTile(
                  icon: Icons.add_location_alt_rounded,
                  iconColor: AppColors.forestGreen,
                  title: 'Submit a Hidden Spot',
                  subtitle: 'Share unmapped spots for moderator verification',
                  onTap: () => context.push(Routes.submitSpot),
                ),
                _LuxuryTile(
                  icon: Icons.location_history_rounded,
                  iconColor: AppColors.muted,
                  title: 'My Submitted Spots',
                  subtitle: 'Track verification status of your contributions',
                  onTap: () => context.push(Routes.mySpots),
                ),
              ],
            ),
          ),

          AppSpacing.gapMd,

          // SECTION 3: Preferences & Safety
          const _SectionHeader(title: 'Preferences & Safety 🛡️', index: 4),
          Padding(
            padding: const EdgeInsets.symmetric(horizontal: AppSpacing.lg),
            child: _LuxuryCardGroup(
              children: [
                _LuxuryTile(
                  icon: Icons.tune_rounded,
                  iconColor: AppColors.ink,
                  title: 'Travel Preferences',
                  subtitle: 'Pace, budget band & vehicle preferences',
                  onTap: () => context.push(Routes.preferences),
                ),
                _LuxuryTile(
                  icon: Icons.emergency_rounded,
                  iconColor: AppColors.danger,
                  title: 'Emergency Contacts',
                  subtitle: '1122, Mountain Rescue & Offline Helplines',
                  onTap: () => context.push(Routes.emergency),
                ),
                _LuxuryTile(
                  icon: Icons.settings_outlined,
                  iconColor: AppColors.ink,
                  title: 'App Settings & Alerts',
                  subtitle: 'Notification rules & data saving',
                  onTap: () => context.push(Routes.settings),
                ),
                _LuxuryTile(
                  icon: Icons.help_outline_rounded,
                  iconColor: AppColors.muted,
                  title: 'Help & FAQs',
                  subtitle: 'How the AI optimizer and hidden spots work',
                  onTap: () => context.push(Routes.help),
                ),
                _LuxuryTile(
                  icon: Icons.camera_alt_outlined,
                  iconColor: AppColors.muted,
                  title: 'Photo Credits & Licenses',
                  subtitle: 'Attribution for mountain photographers',
                  onTap: _showCredits,
                ),
              ],
            ),
          ),

          AppSpacing.gapLg,

          // Logout and Delete Account Actions
          Padding(
            padding: const EdgeInsets.symmetric(horizontal: AppSpacing.lg),
            child: Row(
              children: [
                Expanded(
                  child: OutlinedButton.icon(
                    style: OutlinedButton.styleFrom(
                      side: const BorderSide(color: AppColors.line),
                      foregroundColor: AppColors.ink,
                      padding: const EdgeInsets.symmetric(vertical: 12),
                      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(AppRadius.pill)),
                    ),
                    icon: const Icon(Icons.logout_rounded, size: 18),
                    label: const Text(
                      AppStrings.logout,
                      style: TextStyle(fontWeight: FontWeight.w600),
                    ),
                    onPressed: () => _run(ref.read(authControllerProvider.notifier).logout),
                  ),
                ),
                if (user != null && !AppConstants.staffRoles.contains(user.role)) ...[
                  AppSpacing.gapSm,
                  TextButton(
                    style: TextButton.styleFrom(
                      foregroundColor: AppColors.dangerText,
                      padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 12),
                    ),
                    onPressed: _deleteAccount,
                    child: const Text(
                      AppStrings.deleteAccount,
                      style: TextStyle(fontWeight: FontWeight.w600, fontSize: 13),
                    ),
                  ),
                ],
              ],
            ),
          ),

          AppSpacing.gapXl,

          // Brand Logo & Version Footer
          Center(
            child: Column(
              children: [
                Image.asset(
                  'assets/icons/logo_mark.png',
                  width: 38,
                  height: 38,
                ),
                const SizedBox(height: 8),
                const Text(
                  '${AppConstants.appName} v${AppConstants.appVersion}',
                  style: TextStyle(
                    fontSize: 12,
                    fontWeight: FontWeight.w700,
                    color: AppColors.muted,
                    letterSpacing: 0.2,
                  ),
                ),
                const SizedBox(height: 2),
                const Text(
                  AppConstants.tagline,
                  style: TextStyle(
                    fontSize: 11,
                    color: AppColors.mutedLight,
                  ),
                ),
              ],
            ),
          ),
        ],
      ),
    );
  }
}

class _SectionHeader extends StatelessWidget {
  const _SectionHeader({required this.title, required this.index});
  final String title;
  final int index;

  @override
  Widget build(BuildContext context) {
    return Padding(
      padding: const EdgeInsets.fromLTRB(AppSpacing.lg, AppSpacing.sm, AppSpacing.lg, AppSpacing.xs),
      child: Reveal(
        index: index,
        child: Text(
          title,
          style: const TextStyle(
            fontSize: 14,
            fontWeight: FontWeight.w700,
            color: AppColors.ink,
            letterSpacing: 0.1,
          ),
        ),
      ),
    );
  }
}

class _LuxuryStat extends StatelessWidget {
  const _LuxuryStat({
    required this.value,
    required this.label,
    required this.icon,
    required this.color,
  });

  final String value;
  final String label;
  final IconData icon;
  final Color color;

  @override
  Widget build(BuildContext context) {
    return Expanded(
      child: Container(
        padding: const EdgeInsets.symmetric(horizontal: AppSpacing.sm, vertical: AppSpacing.md),
        decoration: BoxDecoration(
          color: AppColors.white,
          borderRadius: AppRadius.card,
          border: Border.all(color: AppColors.cardBorder, width: 1.2),
          boxShadow: const [
            BoxShadow(
              color: Color(0x06000000),
              blurRadius: 6,
              offset: Offset(0, 2),
            ),
          ],
        ),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Icon(icon, size: 18, color: color),
            const SizedBox(height: 6),
            Text(
              value,
              style: AppTypography.serif(size: 20, weight: FontWeight.w700, color: AppColors.ink),
            ),
            const SizedBox(height: 2),
            Text(
              label,
              maxLines: 1,
              overflow: TextOverflow.ellipsis,
              style: const TextStyle(
                fontSize: 11,
                color: AppColors.muted,
                fontWeight: FontWeight.w500,
              ),
            ),
          ],
        ),
      ),
    );
  }
}

class _LuxuryCardGroup extends StatelessWidget {
  const _LuxuryCardGroup({required this.children});
  final List<Widget> children;

  @override
  Widget build(BuildContext context) {
    return Card(
      elevation: 0,
      shape: RoundedRectangleBorder(
        borderRadius: AppRadius.card,
        side: const BorderSide(color: AppColors.cardBorder, width: 1.2),
      ),
      clipBehavior: Clip.antiAlias,
      child: Column(
        children: [
          for (var i = 0; i < children.length; i++) ...[
            children[i],
            if (i < children.length - 1) const Divider(height: 1, indent: 56, color: AppColors.line),
          ],
        ],
      ),
    );
  }
}

class _LuxuryTile extends StatelessWidget {
  const _LuxuryTile({
    required this.icon,
    required this.iconColor,
    required this.title,
    required this.subtitle,
    required this.onTap,
    this.trailing,
  });

  final IconData icon;
  final Color iconColor;
  final String title;
  final String subtitle;
  final VoidCallback onTap;
  final Widget? trailing;

  @override
  Widget build(BuildContext context) {
    return InkWell(
      onTap: onTap,
      child: Padding(
        padding: const EdgeInsets.symmetric(horizontal: AppSpacing.md, vertical: 12),
        child: Row(
          children: [
            Container(
              width: 36,
              height: 36,
              decoration: BoxDecoration(
                color: iconColor.withValues(alpha: 0.09),
                shape: BoxShape.circle,
              ),
              child: Icon(icon, size: 18, color: iconColor),
            ),
            AppSpacing.gapMd,
            Expanded(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(
                    title,
                    style: const TextStyle(
                      fontSize: 14,
                      fontWeight: FontWeight.w600,
                      color: AppColors.ink,
                    ),
                  ),
                  const SizedBox(height: 1),
                  Text(
                    subtitle,
                    style: const TextStyle(
                      fontSize: 12,
                      color: AppColors.muted,
                    ),
                  ),
                ],
              ),
            ),
            if (trailing != null) ...[
              trailing!,
              AppSpacing.gapXs,
            ],
            const Icon(Icons.chevron_right_rounded, size: 18, color: AppColors.mutedLight),
          ],
        ),
      ),
    );
  }
}
