import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../../../../core/constants/app_strings.dart';
import '../../../../core/dummy/dummy_data.dart';
import '../../../../core/theme/app_colors.dart';
import '../../../../core/theme/app_motion.dart';
import '../../../../core/theme/app_spacing.dart';
import '../../../../core/utils/formatters.dart';
import '../../../../core/widgets/app_map.dart';
import '../../../../core/widgets/controls.dart';
import '../../../../core/widgets/primary_button.dart';
import '../../../account/data/user_data.dart';
import '../providers/trips_providers.dart';

/// Map above, and a red "live" panel that makes the sharing impossible to miss.
class FamilyLiveScreen extends ConsumerStatefulWidget {
  const FamilyLiveScreen({super.key, required this.tripId});
  final String tripId;

  @override
  ConsumerState<FamilyLiveScreen> createState() => _FamilyLiveScreenState();
}

class _FamilyLiveScreenState extends ConsumerState<FamilyLiveScreen> with SingleTickerProviderStateMixin {
  late final _pulse = AnimationController(vsync: this, duration: AppMotion.shimmer)..repeat(reverse: true);

  @override
  void dispose() {
    _pulse.dispose();
    super.dispose();
  }

  void _stop() {
    ref.read(userDataProvider.notifier).setAll({UserKeys.sharingWith: <String>[], UserKeys.shareUntil: null});
    context.pop();
  }

  @override
  Widget build(BuildContext context) {
    final text = Theme.of(context).textTheme;
    final trip = ref.watch(tripControllerProvider(widget.tripId));
    final user = ref.watch(userDataProvider);
    final ids = user.ids(UserKeys.sharingWith);
    final names = ref.watch(dummyDataProvider).contacts.where((c) => ids.contains(c['id'])).map((c) => c['name'] as String).join(', ');
    final here = trip.allStops.firstOrNull?.place;
    final until = user.shareUntil;

    return Scaffold(
      body: Column(
        children: [
          Expanded(
            child: Stack(
              children: [
                Positioned.fill(
                  child: AppMap(
                    pins: [if (here != null) MapPin(id: 'me', point: here.latLng, label: AppStrings.you[0], hidden: true)],
                    fit: [if (here != null) here.latLng],
                    fitKey: here?.id,
                  ),
                ),
                Positioned(
                  left: AppSpacing.md,
                  top: MediaQuery.paddingOf(context).top + AppSpacing.sm,
                  child: const RoundBackButton(),
                ),
              ],
            ),
          ),
          Container(
            color: AppColors.danger,
            padding: const EdgeInsets.all(AppSpacing.lg),
            child: SafeArea(
              top: false,
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.stretch,
                children: [
                  Row(
                    children: [
                      FadeTransition(
                        opacity: _pulse,
                        child: const CircleAvatar(radius: 7, backgroundColor: AppColors.white),
                      ),
                      AppSpacing.gapSm,
                      Text(AppStrings.sharingLive, style: text.headlineSmall?.copyWith(color: AppColors.white)),
                      const Spacer(),
                      if (until != null)
                        Text(AppStrings.sharingUntil(Fmt.time(until)), style: text.bodySmall?.copyWith(color: AppColors.white)),
                    ],
                  ),
                  AppSpacing.gapXs,
                  Text(AppStrings.sharingWith(names), style: text.bodyLarge?.copyWith(color: AppColors.white)),
                  if (here != null)
                    Text('${AppStrings.nearStop} ${here.name}', style: text.bodyMedium?.copyWith(color: AppColors.white)),
                  AppSpacing.gapMd,
                  PrimaryButton(label: AppStrings.stopSharing, onPressed: _stop),
                ],
              ),
            ),
          ),
        ],
      ),
    );
  }
}
