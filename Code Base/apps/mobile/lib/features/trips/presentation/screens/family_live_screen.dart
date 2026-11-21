import 'dart:async';

import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:latlong2/latlong.dart';
import 'package:share_plus/share_plus.dart';

import '../../../../core/constants/app_constants.dart';
import '../../../../core/constants/app_strings.dart';
import '../../../../core/network/api_exception.dart';
import '../../../../core/theme/app_colors.dart';
import '../../../../core/theme/app_motion.dart';
import '../../../../core/theme/app_spacing.dart';
import '../../../../core/utils/formatters.dart';
import '../../../../core/utils/location.dart';
import '../../../../core/utils/logger.dart';
import '../../../../core/widgets/app_map.dart';
import '../../../../core/widgets/controls.dart';
import '../../../../core/widgets/primary_button.dart';
import '../../../../core/widgets/state_views.dart';
import '../../data/social_repository.dart';
import '../providers/trips_providers.dart';

/// Map above, and a red "live" panel that makes the sharing impossible to miss.
/// While open it sends the phone's position every [AppConstants.sharePingInterval].
class FamilyLiveScreen extends ConsumerStatefulWidget {
  const FamilyLiveScreen({super.key, required this.tripId});
  final String tripId;

  @override
  ConsumerState<FamilyLiveScreen> createState() => _FamilyLiveScreenState();
}

class _FamilyLiveScreenState extends ConsumerState<FamilyLiveScreen> with SingleTickerProviderStateMixin {
  late final _pulse = AnimationController(vsync: this, duration: AppMotion.shimmer)..repeat(reverse: true);
  Timer? _timer;
  LatLng? _here;
  bool _stopping = false;

  @override
  void initState() {
    super.initState();
    _timer = Timer.periodic(AppConstants.sharePingInterval, (_) => _ping());
    WidgetsBinding.instance.addPostFrameCallback((_) => _ping());
  }

  @override
  void dispose() {
    _timer?.cancel();
    _pulse.dispose();
    super.dispose();
  }

  Future<void> _ping() async {
    final share = ref.read(liveShareProvider(widget.tripId)).valueOrNull;
    if (share == null) return;
    final here = await currentPosition();
    if (here == null || !mounted) return;
    setState(() => _here = here);
    try {
      await ref.read(socialRepositoryProvider).ping(share.code, lat: here.latitude, lng: here.longitude);
    } on ApiException catch (e) {
      AppLogger.d('share ping: ${e.message}');
    }
  }

  Future<void> _stop(FamilyShare share) async {
    setState(() => _stopping = true);
    try {
      await ref.read(socialRepositoryProvider).revokeShare(widget.tripId, share.id);
      ref.invalidate(familySharesProvider(widget.tripId));
      if (mounted) context.pop();
    } on ApiException catch (e) {
      if (mounted) showSnack(context, e.message);
    } finally {
      if (mounted) setState(() => _stopping = false);
    }
  }

  @override
  Widget build(BuildContext context) => Scaffold(
        body: AsyncValueView(
          value: ref.watch(liveShareProvider(widget.tripId)),
          onRetry: () => ref.invalidate(familySharesProvider(widget.tripId)),
          data: (share) => share == null
              ? const SafeArea(
                  child: Column(
                    children: [
                      Align(
                        alignment: Alignment.centerLeft,
                        child: Padding(padding: EdgeInsets.all(AppSpacing.md), child: RoundBackButton()),
                      ),
                      Expanded(child: EmptyView(message: AppStrings.notSharing, icon: Icons.location_off_rounded)),
                    ],
                  ),
                )
              : _live(context, share),
        ),
      );

  Widget _live(BuildContext context, FamilyShare share) {
    final text = Theme.of(context).textTheme;
    final last = share.lastLat == null || share.lastLng == null ? null : LatLng(share.lastLat!, share.lastLng!);
    final here = _here ?? last;

    return Column(
      children: [
        Expanded(
          child: Stack(
            children: [
              Positioned.fill(
                child: AppMap(
                  pins: [if (here != null) MapPin(id: 'me', point: here, label: AppStrings.you[0], hidden: true)],
                  fit: [if (here != null) here],
                  fitKey: here?.toString(),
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
                    Text(AppStrings.sharingUntil(Fmt.time(share.expiresAt)), style: text.bodySmall?.copyWith(color: AppColors.white)),
                  ],
                ),
                AppSpacing.gapXs,
                Text(AppStrings.sharingWith(share.recipientLabel), style: text.bodyLarge?.copyWith(color: AppColors.white)),
                Text(AppStrings.shareCodeLabel(share.code), style: text.bodyMedium?.copyWith(color: AppColors.white)),
                if (share.lastPingAt != null)
                  Text(AppStrings.lastSent(Fmt.time(share.lastPingAt!)), style: text.bodySmall?.copyWith(color: AppColors.white)),
                AppSpacing.gapMd,
                PrimaryButton(
                  accent: true,
                  icon: Icons.ios_share_rounded,
                  label: AppStrings.sendShareCode,
                  onPressed: () => SharePlus.instance.share(ShareParams(text: AppStrings.shareCodeText(share.code))),
                ),
                AppSpacing.gapSm,
                PrimaryButton(label: AppStrings.stopSharing, loading: _stopping, onPressed: () => _stop(share)),
              ],
            ),
          ),
        ),
      ],
    );
  }
}
