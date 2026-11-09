import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:share_plus/share_plus.dart';

import '../../../../core/constants/app_strings.dart';
import '../../../../core/dummy/dummy_data.dart';
import '../../../../core/theme/app_colors.dart';
import '../../../../core/theme/app_spacing.dart';
import '../../../../core/widgets/controls.dart';
import '../../../../core/widgets/primary_button.dart';
import '../../../../shared/models/json.dart';
import '../../../account/data/user_data.dart';
import '../providers/trips_providers.dart';

/// Overlapping faces, a ticket with the invite code, and a vote on each stop.
class GroupTripScreen extends ConsumerWidget {
  const GroupTripScreen({super.key, required this.tripId});
  final String tripId;

  static const _face = 30.0;
  static const _overlap = 40.0;
  static const _codeLength = 6;
  static const _baseVotes = 2;

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final text = Theme.of(context).textTheme;
    final trip = ref.watch(tripControllerProvider(tripId));
    final members = ref.watch(dummyDataProvider).groupMembers;
    final votes = ref.watch(userDataProvider).ids(UserKeys.stopVotes);
    final notifier = ref.read(userDataProvider.notifier);
    final code = tripId.hashCode.abs().toRadixString(36).toUpperCase().padLeft(_codeLength, 'U').substring(0, _codeLength);
    final stops = trip.allStops.toList();

    return Scaffold(
      body: SafeArea(
        child: ListView(
          padding: const EdgeInsets.all(AppSpacing.lg),
          children: [
            const Align(alignment: Alignment.centerLeft, child: RoundBackButton()),
            AppSpacing.gapSm,
            Text(trip.title, style: text.displaySmall),
            AppSpacing.gapSm,
            SizedBox(
              height: _face * 2,
              child: Stack(
                children: [
                  for (final (i, m) in members.indexed)
                    Positioned(
                      left: i * _overlap,
                      child: CircleAvatar(
                        radius: _face,
                        backgroundColor: AppColors.snow,
                        child: CircleAvatar(
                          radius: _face - 3,
                          backgroundColor: i.isEven ? AppColors.teal : AppColors.marigold,
                          child: Text(m.str('name')[0], style: text.titleLarge?.copyWith(color: i.isEven ? AppColors.white : AppColors.ink)),
                        ),
                      ),
                    ),
                ],
              ),
            ),
            AppSpacing.gapXs,
            Text(AppStrings.membersGoing(members.length), style: text.titleMedium?.copyWith(color: AppColors.teal)),
            Text(members.map((Json m) => '${m.str('name')} (${m.str('role')})').join(', '), style: text.bodySmall),
            AppSpacing.gapLg,
            Container(
              padding: const EdgeInsets.all(AppSpacing.lg),
              decoration: BoxDecoration(
                color: AppColors.marigold,
                borderRadius: AppRadius.card,
              ),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.stretch,
                children: [
                  Text(AppStrings.inviteCode, style: text.titleSmall, textAlign: TextAlign.center),
                  Text(code, style: text.displayLarge?.copyWith(letterSpacing: 6), textAlign: TextAlign.center),
                  AppSpacing.gapSm,
                  PrimaryButton(
                    label: AppStrings.copyInvite,
                    icon: Icons.ios_share_rounded,
                    onPressed: () => SharePlus.instance.share(ShareParams(text: AppStrings.inviteText(trip.title, code))),
                  ),
                ],
              ),
            ),
            AppSpacing.gapLg,
            Text(AppStrings.voteStops, style: text.headlineSmall),
            for (final s in stops)
              ListTile(
                contentPadding: EdgeInsets.zero,
                title: Text(s.place.name, style: text.titleMedium),
                subtitle: Text(
                  AppStrings.votes(_baseVotes + (votes.contains(s.place.id) ? 1 : 0)),
                  style: text.bodySmall,
                ),
                trailing: IconButton(
                  tooltip: AppStrings.voteStops,
                  icon: Icon(
                    votes.contains(s.place.id) ? Icons.thumb_up_alt_rounded : Icons.thumb_up_off_alt_rounded,
                    color: AppColors.teal,
                  ),
                  onPressed: () => notifier.toggle(UserKeys.stopVotes, s.place.id),
                ),
              ),
          ],
        ),
      ),
    );
  }
}
