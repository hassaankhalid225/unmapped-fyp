import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../../../core/constants/app_strings.dart';
import '../../../../core/network/api_exception.dart';
import '../../../../core/theme/app_colors.dart';
import '../../../../core/theme/app_spacing.dart';
import '../../../../core/utils/formatters.dart';
import '../../../../core/widgets/controls.dart';
import '../../../../core/widgets/primary_button.dart';
import '../../../../core/widgets/state_views.dart';
import '../../../bookings/data/bookings_repository.dart';
import '../../../bookings/presentation/providers/bookings_providers.dart';
import '../../data/guides_repository.dart';
import '../providers/guides_providers.dart';

/// A profile with big initials and a price calculator docked at the bottom.
class GuideDetailScreen extends ConsumerStatefulWidget {
  const GuideDetailScreen({super.key, required this.guideId});
  final String guideId;

  @override
  ConsumerState<GuideDetailScreen> createState() => _GuideDetailScreenState();
}

class _GuideDetailScreenState extends ConsumerState<GuideDetailScreen> {
  static const _initialsSize = 110.0;
  static const _maxDays = 14;
  int _days = 2;
  DateTime _start = DateTime.now().add(const Duration(days: 7));
  bool _busy = false;
  Booking? _booked;

  /// POST /bookings (guide). The server prices it and returns a booking code.
  Future<void> _book() async {
    setState(() => _busy = true);
    try {
      final b = await ref.read(bookingsRepositoryProvider).book(
            type: BookingType.guide,
            targetId: widget.guideId,
            startDate: _start,
            days: _days,
          );
      ref.invalidate(myBookingsProvider);
      if (!mounted) return;
      setState(() => _booked = b);
      showSnack(context, AppStrings.bookingConfirmed(b.code));
    } on ApiException catch (e) {
      if (mounted) showSnack(context, e.message);
    } finally {
      if (mounted) setState(() => _busy = false);
    }
  }

  Future<void> _pickDate() async {
    final now = DateTime.now();
    final d = await showDatePicker(
      context: context,
      firstDate: now,
      lastDate: now.add(const Duration(days: 365)),
      initialDate: _start,
    );
    if (d != null) setState(() => _start = d);
  }

  @override
  Widget build(BuildContext context) => Scaffold(
        body: SafeArea(
          child: AsyncValueView(
            value: ref.watch(guideProvider(widget.guideId)),
            onRetry: () => ref.invalidate(guideProvider(widget.guideId)),
            data: _body,
          ),
        ),
      );

  Widget _body(Guide g) {
    final text = Theme.of(context).textTheme;
    final booked = _booked;

    return Column(
          children: [
            Expanded(
              child: ListView(
                padding: const EdgeInsets.all(AppSpacing.lg),
                children: [
                  const Align(alignment: Alignment.centerLeft, child: RoundBackButton()),
                  Text(g.initials, style: text.displayLarge?.copyWith(fontSize: _initialsSize, color: AppColors.tealMist)),
                  Text(g.name, style: text.displayMedium),
                  Text(
                    [AppStrings.tripsDone(g.tripsCompleted), '★ ${g.rating}', if (g.isVerified) AppStrings.verified].join(' · '),
                    style: text.titleMedium?.copyWith(color: AppColors.teal),
                  ),
                  if (g.bio != null) ...[AppSpacing.gapMd, Text(g.bio!, style: text.bodyLarge)],
                  AppSpacing.gapLg,
                  Text(AppStrings.speaks, style: text.titleSmall),
                  AppSpacing.gapXs,
                  Wrap(spacing: AppSpacing.xs, children: [for (final l in g.languages) TagLabel(text: l)]),
                  if (g.specialties.isNotEmpty) ...[
                    AppSpacing.gapMd,
                    Wrap(spacing: AppSpacing.xs, runSpacing: AppSpacing.xs, children: [for (final sp in g.specialties) TagLabel(text: sp)]),
                  ],
                ],
              ),
            ),
            DecoratedBox(
              decoration: sheetDecoration(),
              child: Padding(
                padding: const EdgeInsets.all(AppSpacing.lg),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.stretch,
                  children: [
                    Row(
                      children: [
                        Expanded(child: Text(AppStrings.howManyGuideDays, style: text.titleMedium)),
                        IconButton(
                          tooltip: AppStrings.back,
                          onPressed: _days > 1 ? () => setState(() => _days--) : null,
                          icon: const Icon(Icons.remove_circle_outline_rounded),
                        ),
                        Text('$_days', style: text.headlineSmall),
                        IconButton(
                          tooltip: AppStrings.continueLabel,
                          onPressed: _days < _maxDays ? () => setState(() => _days++) : null,
                          icon: const Icon(Icons.add_circle_outline_rounded),
                        ),
                      ],
                    ),
                    TextButton.icon(
                      onPressed: _pickDate,
                      icon: const Icon(Icons.event_rounded),
                      label: Text('${AppStrings.startDate}: ${Fmt.dayDate(_start)}'),
                    ),
                    Text(
                      '${AppStrings.estimated}: ${Fmt.pkr(_days * g.dailyRatePkr)}',
                      style: text.headlineSmall?.copyWith(color: AppColors.teal),
                    ),
                    AppSpacing.gapSm,
                    PrimaryButton(
                      accent: true,
                      loading: _busy,
                      label: booked == null ? AppStrings.requestGuide : AppStrings.bookingConfirmed(booked.code),
                      onPressed: booked == null ? _book : null,
                    ),
                  ],
                ),
              ),
            ),
          ],
        );
  }
}
