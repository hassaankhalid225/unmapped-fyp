import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../../../core/constants/app_strings.dart';
import '../../../../core/network/api_exception.dart';
import '../../../../core/theme/app_colors.dart';
import '../../../../core/theme/app_spacing.dart';
import '../../../../core/utils/formatters.dart';
import '../../../../core/widgets/controls.dart';
import '../../../../core/widgets/motion.dart';
import '../../../../core/widgets/state_views.dart';
import '../../data/bookings_repository.dart';
import '../providers/bookings_providers.dart';

/// Guide and experience bookings as tickets, newest first, with cancel for open ones.
class MyBookingsScreen extends ConsumerWidget {
  const MyBookingsScreen({super.key});

  Future<void> _cancel(BuildContext context, WidgetRef ref, Booking b) async {
    final yes = await confirmDestructive(
      context,
      title: AppStrings.cancelBooking,
      body: AppStrings.cancelBookingBody(b.code),
      action: AppStrings.cancelBooking,
    );
    if (!yes) return;
    try {
      await ref.read(bookingsRepositoryProvider).cancel(b.id);
      ref.invalidate(myBookingsProvider);
      if (context.mounted) showSnack(context, AppStrings.bookingCancelled);
    } on ApiException catch (e) {
      if (context.mounted) showSnack(context, e.message);
    }
  }

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final text = Theme.of(context).textTheme;
    return Scaffold(
      body: SafeArea(
        child: RefreshIndicator(
          onRefresh: () => ref.refresh(myBookingsProvider.future),
          child: ListView(
            padding: const EdgeInsets.all(AppSpacing.lg),
            children: [
              const Align(alignment: Alignment.centerLeft, child: RoundBackButton()),
              AppSpacing.gapSm,
              Text(AppStrings.myBookings, style: text.displayMedium),
              AppSpacing.gapLg,
              AsyncValueView(
                value: ref.watch(myBookingsProvider),
                onRetry: () => ref.invalidate(myBookingsProvider),
                data: (list) => list.isEmpty
                    ? const EmptyView(message: AppStrings.noBookings, icon: Icons.confirmation_number_outlined)
                    : Column(
                        children: [
                          for (final (i, b) in list.indexed)
                            Reveal(
                              index: i,
                              child: Container(
                                margin: const EdgeInsets.only(bottom: AppSpacing.sm),
                                padding: const EdgeInsets.all(AppSpacing.md),
                                decoration: BoxDecoration(color: AppColors.white, borderRadius: AppRadius.card),
                                child: Column(
                                  crossAxisAlignment: CrossAxisAlignment.start,
                                  children: [
                                    Row(
                                      children: [
                                        Expanded(
                                          child: Text(b.itemTitle ?? AppStrings.bookingKind(b.type.name), style: text.titleLarge),
                                        ),
                                        TagLabel(text: AppStrings.bookingStatus(b.status)),
                                      ],
                                    ),
                                    AppSpacing.gapXs,
                                    Text(
                                      [
                                        b.code,
                                        Fmt.dayDate(b.startDate),
                                        AppStrings.dayCount(b.days),
                                        AppStrings.guestCount(b.guests),
                                      ].join(' · '),
                                      style: text.bodySmall,
                                    ),
                                    AppSpacing.gapXs,
                                    Row(
                                      children: [
                                        Text(Fmt.pkr(b.totalPkr), style: text.titleMedium?.copyWith(color: AppColors.teal)),
                                        const Spacer(),
                                        if (b.canCancel)
                                          TextButton(
                                            style: TextButton.styleFrom(foregroundColor: AppColors.dangerText),
                                            onPressed: () => _cancel(context, ref, b),
                                            child: const Text(AppStrings.cancelBooking),
                                          ),
                                      ],
                                    ),
                                  ],
                                ),
                              ),
                            ),
                        ],
                      ),
              ),
            ],
          ),
        ),
      ),
    );
  }
}
