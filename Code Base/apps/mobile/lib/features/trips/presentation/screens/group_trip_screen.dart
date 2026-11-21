import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:share_plus/share_plus.dart';

import '../../../../core/constants/app_strings.dart';
import '../../../../core/network/api_exception.dart';
import '../../../../core/theme/app_colors.dart';
import '../../../../core/theme/app_spacing.dart';
import '../../../../core/widgets/controls.dart';
import '../../../../core/widgets/primary_button.dart';
import '../../../../core/widgets/state_views.dart';
import '../../data/social_repository.dart';
import '../providers/trips_providers.dart';

/// Overlapping faces of the members, and a ticket with the invite code (POST /trips/{id}/invite).
class GroupTripScreen extends ConsumerStatefulWidget {
  const GroupTripScreen({super.key, required this.tripId});
  final String tripId;

  @override
  ConsumerState<GroupTripScreen> createState() => _GroupTripScreenState();
}

class _GroupTripScreenState extends ConsumerState<GroupTripScreen> {
  static const _face = 30.0;
  static const _overlap = 40.0;
  String? _code;
  bool _busy = false;

  Future<void> _invite() async {
    setState(() => _busy = true);
    try {
      final code = await ref.read(socialRepositoryProvider).invite(widget.tripId);
      if (mounted) setState(() => _code = code);
    } on ApiException catch (e) {
      if (mounted) showSnack(context, e.message);
    } finally {
      if (mounted) setState(() => _busy = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    final text = Theme.of(context).textTheme;
    final title = ref.watch(tripControllerProvider(widget.tripId)).valueOrNull?.title ?? '';
    final members = ref.watch(tripMembersProvider(widget.tripId));
    final code = _code;

    return Scaffold(
      body: SafeArea(
        child: ListView(
          padding: const EdgeInsets.all(AppSpacing.lg),
          children: [
            const Align(alignment: Alignment.centerLeft, child: RoundBackButton()),
            AppSpacing.gapSm,
            Text(title, style: text.displaySmall),
            AppSpacing.gapSm,
            AsyncValueView(
              value: members,
              onRetry: () => ref.invalidate(tripMembersProvider(widget.tripId)),
              loading: const LoadingView(rows: 1),
              data: (list) => Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  if (list.isNotEmpty)
                    SizedBox(
                      height: _face * 2,
                      child: Stack(
                        children: [
                          for (final (i, m) in list.indexed)
                            Positioned(
                              left: i * _overlap,
                              child: CircleAvatar(
                                radius: _face,
                                backgroundColor: AppColors.snow,
                                child: CircleAvatar(
                                  radius: _face - 3,
                                  backgroundColor: i.isEven ? AppColors.teal : AppColors.marigold,
                                  backgroundImage: m.avatarUrl == null ? null : NetworkImage(m.avatarUrl!),
                                  child: m.avatarUrl != null || m.fullName.isEmpty
                                      ? null
                                      : Text(
                                          m.fullName[0],
                                          style: text.titleLarge?.copyWith(color: i.isEven ? AppColors.white : AppColors.ink),
                                        ),
                                ),
                              ),
                            ),
                        ],
                      ),
                    ),
                  AppSpacing.gapXs,
                  Text(AppStrings.membersGoing(list.length), style: text.titleMedium?.copyWith(color: AppColors.teal)),
                  Text(
                    list.map((m) => '${m.fullName} (${AppStrings.memberRole(m.role)})').join(', '),
                    style: text.bodySmall,
                  ),
                ],
              ),
            ),
            AppSpacing.gapLg,
            Container(
              padding: const EdgeInsets.all(AppSpacing.lg),
              decoration: BoxDecoration(color: AppColors.marigold, borderRadius: AppRadius.card),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.stretch,
                children: [
                  Text(AppStrings.inviteCode, style: text.titleSmall, textAlign: TextAlign.center),
                  if (code != null)
                    Text(code, style: text.displayLarge?.copyWith(letterSpacing: 6), textAlign: TextAlign.center)
                  else
                    Text(AppStrings.inviteHint, style: text.bodyMedium, textAlign: TextAlign.center),
                  AppSpacing.gapSm,
                  PrimaryButton(
                    label: code == null ? AppStrings.createInvite : AppStrings.copyInvite,
                    icon: code == null ? Icons.group_add_rounded : Icons.ios_share_rounded,
                    loading: _busy,
                    onPressed: code == null
                        ? _invite
                        : () => SharePlus.instance.share(ShareParams(text: AppStrings.inviteText(title, code))),
                  ),
                ],
              ),
            ),
          ],
        ),
      ),
    );
  }
}
