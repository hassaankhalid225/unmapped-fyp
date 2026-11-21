import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../../../../core/constants/app_strings.dart';
import '../../../../core/router/route_names.dart';
import '../../../../core/services/notification_service.dart';
import '../../../../core/theme/app_colors.dart';
import '../../../../core/theme/app_spacing.dart';
import '../../data/device_settings.dart';

/// A plain native-style settings list with an app bar.
class SettingsScreen extends ConsumerWidget {
  const SettingsScreen({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final text = Theme.of(context).textTheme;
    final user = ref.watch(deviceSettingsProvider);
    final notifier = ref.read(deviceSettingsProvider.notifier);

    Widget heading(String s) => Padding(
          padding: const EdgeInsets.fromLTRB(AppSpacing.lg, AppSpacing.lg, AppSpacing.lg, AppSpacing.xs),
          child: Text(s, style: text.titleSmall?.copyWith(color: AppColors.teal)),
        );
    Widget toggle(String title, String hint, String key, {bool fallback = true}) => SwitchListTile(
          activeThumbColor: AppColors.teal,
          title: Text(title, style: text.titleMedium),
          subtitle: Text(hint, style: text.bodySmall),
          value: user.flag(key, fallback: fallback),
          onChanged: (v) => notifier.set(key, v),
        );
    Widget link(String title, String route) => ListTile(
          title: Text(title, style: text.titleMedium),
          trailing: const Icon(Icons.chevron_right_rounded, color: AppColors.muted),
          onTap: () => context.push(route),
        );

    return Scaffold(
      appBar: AppBar(title: const Text(AppStrings.settings), backgroundColor: AppColors.snow),
      body: ListView(
        children: [
          heading(AppStrings.settingsAlerts),
          toggle(AppStrings.notifyRoad, AppStrings.notifyRoadHint, DeviceSettingsKeys.notifyAlerts),
          toggle(AppStrings.notifyTrips, AppStrings.notifyTripsHint, DeviceSettingsKeys.notifyTrips),
          ListTile(
            title: Text(AppStrings.testNotification, style: text.titleMedium),
            trailing: const Icon(Icons.notifications_active_rounded, color: AppColors.teal),
            onTap: () => ref.read(notificationServiceProvider).show(AppStrings.testTitle, AppStrings.testBody),
          ),
          heading('Language / زبان'),
          SwitchListTile(
            activeThumbColor: AppColors.teal,
            title: Text('اردو (Urdu UI)', style: text.titleMedium),
            subtitle: Text(user.urdu ? 'اردو زبان فعال ہے' : 'Switch app interface to Urdu', style: text.bodySmall),
            value: user.urdu,
            onChanged: (v) => notifier.set(DeviceSettingsKeys.langUr, v),
          ),
          heading(AppStrings.settingsData),
          toggle(AppStrings.wifiPhotos, AppStrings.wifiPhotosHint, DeviceSettingsKeys.wifiPhotos, fallback: false),
          link(AppStrings.offlineTrips, Routes.offlineTrips),
          heading(AppStrings.settingsAbout),
          link(AppStrings.about, Routes.about),
          link(AppStrings.legal, Routes.legal),
        ],
      ),
    );
  }
}
