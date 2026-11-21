import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../../../../core/constants/app_constants.dart';
import '../../../../core/constants/app_enums.dart';
import '../../../../core/constants/app_strings.dart';
import '../../../../core/router/route_names.dart';
import '../../../../core/theme/app_colors.dart';
import '../../../../core/theme/app_motion.dart';
import '../../../../core/theme/app_spacing.dart';
import '../../../../core/utils/formatters.dart';
import '../../../../core/widgets/controls.dart';
import '../../../../core/widgets/motion.dart';
import '../../../../core/widgets/primary_button.dart';
import '../../../../core/widgets/valley_scene.dart';
import '../../../../core/network/api_exception.dart';
import '../providers/trips_providers.dart';
import '../widgets/generating_view.dart';

class PlanTripScreen extends ConsumerStatefulWidget {
  const PlanTripScreen({super.key});

  @override
  ConsumerState<PlanTripScreen> createState() => _PlanTripScreenState();
}

class _PlanTripScreenState extends ConsumerState<PlanTripScreen> {
  static const _ctaClearance = 104.0;
  bool _locating = false;

  PlanFormController get _ctrl => ref.read(planFormProvider.notifier);

  Future<void> _pickDate() async {
    final now = DateTime.now();
    final d = await showDatePicker(
      context: context,
      firstDate: now,
      lastDate: now.add(const Duration(days: 365)),
      initialDate: ref.read(planFormProvider).startDate,
    );
    if (d != null) _ctrl.update((f) => f.copyWith(startDate: d));
  }

  Future<void> _useCurrent() async {
    setState(() => _locating = true);
    final found = await _ctrl.useCurrentLocation();
    if (!mounted) return;
    setState(() => _locating = false);
    if (!found) showSnack(context, AppStrings.locationUnavailable);
  }

  bool _planning = false;

  /// POST /trips: shows the planner animation until the server returns the itinerary.
  Future<void> _submit() async {
    setState(() => _planning = true);
    try {
      final trip = await _ctrl.submit();
      if (mounted) context.pushReplacement(Routes.trip(trip.id));
    } on ApiException catch (e) {
      if (!mounted) return;
      setState(() => _planning = false);
      showSnack(context, e.isOffline ? AppStrings.planNeedsNetwork : e.message);
    }
  }

  void _moreOptions() => showModalBottomSheet<void>(context: context, builder: (_) => const _BudgetTransportSheet());

  @override
  Widget build(BuildContext context) => Scaffold(
        body: _planning ? GeneratingView(regionName: ref.read(planFormProvider).region?.shortName) : _form(context),
      );

  Widget _form(BuildContext context) {
    final form = ref.watch(planFormProvider);
    final text = Theme.of(context).textTheme;
    final top = MediaQuery.paddingOf(context).top;
    final region = form.region;
    final scene = ValleyScene(kind: SceneKind.forText(region?.slug), scrim: SceneScrim.bottom);

    Widget title(String s) => Padding(
          padding: const EdgeInsets.only(top: AppSpacing.lg, bottom: AppSpacing.sm - 2),
          child: Text(s, style: text.headlineSmall),
        );

    return Stack(
      key: const ValueKey('form'),
      children: [
        ListView(
          padding: const EdgeInsets.only(bottom: _ctaClearance),
          children: [
            SizedBox(
              height: AppSizes.planHeader,
              child: Stack(
                fit: StackFit.expand,
                children: [
                  if (region == null) scene else Hero(tag: AppMotion.regionHero(region.slug), child: scene),
                  Positioned(
                    left: AppSpacing.lg,
                    right: AppSpacing.lg,
                    bottom: AppSizes.sheetOverlap + AppSpacing.xs,
                    child: Text(
                      region == null ? AppStrings.newTrip : AppStrings.yourTrip(region.shortName),
                      style: text.displayMedium?.copyWith(color: AppColors.white),
                    ),
                  ),
                  Positioned(
                    left: 0,
                    right: 0,
                    bottom: 0,
                    height: AppSizes.sheetOverlap,
                    child: DecoratedBox(decoration: sheetDecoration()),
                  ),
                ],
              ),
            ),
            Padding(
              padding: AppSpacing.screenPadding,
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Reveal(
                    child: _RouteCard(
                      from: form.startLabel,
                      to: region?.name,
                      locating: _locating,
                      onFrom: () => context.push(Routes.pickStart),
                      onTo: () => context.push(Routes.pickDestination),
                      onCurrent: _useCurrent,
                    ),
                  ),
                  AppSpacing.gapXs,
                  Reveal(
                    index: 1,
                    child: _InfoTile(
                      caption: AppStrings.startDate,
                      value: Fmt.dayDate(form.startDate),
                      onTap: _pickDate,
                    ),
                  ),
                  Reveal(index: 2, child: title(AppStrings.howManyDays)),
                  Reveal(
                    index: 2,
                    child: _DaysInput(days: form.days, onChanged: (d) => _ctrl.update((f) => f.copyWith(days: d))),
                  ),
                  Reveal(index: 3, child: title(AppStrings.howTravel)),
                  Reveal(
                    index: 3,
                    child: Row(
                      children: [
                        for (final (i, p) in Pace.values.indexed) ...[
                          if (i > 0) AppSpacing.gapXs,
                          Expanded(
                            child: _PaceCard(
                              pace: p,
                              selected: form.pace == p,
                              onTap: () => _ctrl.update((f) => f.copyWith(pace: p)),
                            ),
                          ),
                        ],
                      ],
                    ),
                  ),
                  Reveal(index: 4, child: title(AppStrings.interests)),
                  Reveal(
                    index: 4,
                    child: Wrap(
                      spacing: AppSpacing.xs,
                      runSpacing: AppSpacing.xs,
                      children: [
                        for (final c in PlaceCategory.values.where((c) => c != PlaceCategory.other))
                          SelectPill(
                            label: c.label,
                            selected: form.interests.contains(c),
                            onTap: () => _ctrl.toggleInterest(c),
                          ),
                      ],
                    ),
                  ),
                  AppSpacing.gapMd,
                  Reveal(
                    index: 5,
                    child: _InfoTile(
                      caption: AppStrings.budgetTransport,
                      value: '${form.budget.label}, ${form.vehicle.label}',
                      onTap: _moreOptions,
                    ),
                  ),
                ],
              ),
            ),
          ],
        ),
        Positioned(left: AppSpacing.md, top: top + AppSpacing.sm, child: const RoundBackButton()),
        Positioned(
          left: AppSpacing.lg,
          right: AppSpacing.lg,
          bottom: AppSpacing.md,
          child: SafeArea(
            child: PrimaryButton(
              accent: true,
              label: AppStrings.buildTrip,
              trailingIcon: Icons.arrow_forward_rounded,
              onPressed: form.isValid ? _submit : null,
            ),
          ),
        ),
      ],
    );
  }
}

class _InfoTile extends StatelessWidget {
  const _InfoTile({required this.caption, required this.value, required this.onTap});
  final String caption, value;
  final VoidCallback? onTap;

  @override
  Widget build(BuildContext context) {
    final text = Theme.of(context).textTheme;
    return Pressable(
      onTap: onTap,
      label: '$caption, $value',
      child: Container(
        width: double.infinity,
        padding: const EdgeInsets.all(AppSpacing.sm),
        decoration: BoxDecoration(color: AppColors.white, borderRadius: AppRadius.card),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(caption, style: text.bodySmall),
            Text(value, style: text.titleMedium, maxLines: 1, overflow: TextOverflow.ellipsis),
          ],
        ),
      ),
    );
  }
}

/// Where from and where to, joined by a line like a boarding pass.
class _RouteCard extends StatelessWidget {
  const _RouteCard({
    required this.from,
    required this.to,
    required this.locating,
    required this.onFrom,
    required this.onTo,
    required this.onCurrent,
  });
  final String from;
  final String? to;
  final bool locating;
  final VoidCallback onFrom, onTo, onCurrent;

  static const _rowHeight = 62.0;
  static const _rail = 24.0;

  @override
  Widget build(BuildContext context) {
    final text = Theme.of(context).textTheme;
    Widget row(IconData icon, Color color, String caption, String value, VoidCallback onTap, {bool empty = false}) =>
        Pressable(
          label: '$caption, $value',
          onTap: onTap,
          child: SizedBox(
            height: _rowHeight,
            child: Row(
              children: [
                SizedBox(width: _rail, child: Icon(icon, color: color)),
                AppSpacing.gapSm,
                Expanded(
                  child: Column(
                    mainAxisAlignment: MainAxisAlignment.center,
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text(caption, style: text.bodySmall),
                      Text(
                        value,
                        maxLines: 1,
                        overflow: TextOverflow.ellipsis,
                        style: text.titleMedium?.copyWith(color: empty ? AppColors.teal : AppColors.ink),
                      ),
                    ],
                  ),
                ),
              ],
            ),
          ),
        );

    return Container(
      padding: const EdgeInsets.symmetric(horizontal: AppSpacing.md, vertical: AppSpacing.xxs),
      decoration: BoxDecoration(color: AppColors.white, borderRadius: AppRadius.card),
      child: Column(
        children: [
          row(Icons.trip_origin_rounded, AppColors.teal, AppStrings.startingFrom, from, onFrom),
          Row(
            children: [
              AppSpacing.gapXs,
              const Expanded(child: Divider(height: 1, indent: _rail)),
              TextButton.icon(
                onPressed: locating ? null : onCurrent,
                icon: const Icon(Icons.my_location_rounded, size: 18),
                label: const Text(AppStrings.useCurrent),
              ),
            ],
          ),
          row(
            Icons.place_rounded,
            AppColors.marigold,
            AppStrings.destination,
            to ?? AppStrings.chooseDestination,
            onTo,
            empty: to == null,
          ),
        ],
      ),
    );
  }
}

/// Type the number of days, or nudge it with the buttons.
class _DaysInput extends StatefulWidget {
  const _DaysInput({required this.days, required this.onChanged});
  final int days;
  final ValueChanged<int> onChanged;

  @override
  State<_DaysInput> createState() => _DaysInputState();
}

class _DaysInputState extends State<_DaysInput> {
  late final _field = TextEditingController(text: '${widget.days}');

  @override
  void dispose() {
    _field.dispose();
    super.dispose();
  }

  void _set(int days) {
    final clamped = days.clamp(AppConstants.minTripDays, AppConstants.maxTripDays);
    _field.text = '$clamped';
    widget.onChanged(clamped);
  }

  @override
  Widget build(BuildContext context) => Container(
        padding: const EdgeInsets.symmetric(horizontal: AppSpacing.xs),
        decoration: BoxDecoration(color: AppColors.white, borderRadius: AppRadius.card),
        child: Row(
          children: [
            IconButton(
              tooltip: AppStrings.fewerDays,
              onPressed: widget.days > AppConstants.minTripDays ? () => _set(widget.days - 1) : null,
              icon: const Icon(Icons.remove_rounded, color: AppColors.teal),
            ),
            Expanded(
              child: TextField(
                controller: _field,
                textAlign: TextAlign.center,
                keyboardType: TextInputType.number,
                inputFormatters: [FilteringTextInputFormatter.digitsOnly],
                style: Theme.of(context).textTheme.headlineMedium,
                decoration: const InputDecoration(
                  border: InputBorder.none,
                  enabledBorder: InputBorder.none,
                  focusedBorder: InputBorder.none,
                  filled: false,
                  helperText: AppStrings.daysRange,
                ),
                onChanged: (v) {
                  final typed = int.tryParse(v);
                  if (typed != null && typed >= AppConstants.minTripDays && typed <= AppConstants.maxTripDays) {
                    widget.onChanged(typed);
                  }
                },
                onEditingComplete: () {
                  _set(int.tryParse(_field.text) ?? widget.days);
                  FocusScope.of(context).unfocus();
                },
              ),
            ),
            IconButton(
              tooltip: AppStrings.moreDays,
              onPressed: widget.days < AppConstants.maxTripDays ? () => _set(widget.days + 1) : null,
              icon: const Icon(Icons.add_rounded, color: AppColors.teal),
            ),
          ],
        ),
      );
}

class _PaceCard extends StatelessWidget {
  const _PaceCard({required this.pace, required this.selected, required this.onTap});
  final Pace pace;
  final bool selected;
  final VoidCallback onTap;

  @override
  Widget build(BuildContext context) {
    final text = Theme.of(context).textTheme;
    return Pressable(
      onTap: onTap,
      label: pace.label,
      child: AnimatedContainer(
        duration: AppMotion.base,
        curve: AppMotion.standard,
        height: AppSizes.paceCard,
        padding: const EdgeInsets.symmetric(horizontal: AppSpacing.xxs),
        alignment: Alignment.center,
        decoration: BoxDecoration(
          color: selected ? AppColors.marigold : AppColors.white,
          borderRadius: AppRadius.card,
        ),
        child: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            Text(pace.label, style: text.titleLarge),
            Text(
              pace.hint,
              textAlign: TextAlign.center,
              style: text.bodySmall?.copyWith(color: selected ? AppColors.ink : AppColors.muted),
            ),
          ],
        ),
      ),
    );
  }
}

class _BudgetTransportSheet extends ConsumerWidget {
  const _BudgetTransportSheet();

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final form = ref.watch(planFormProvider);
    final ctrl = ref.read(planFormProvider.notifier);
    final text = Theme.of(context).textTheme;
    return SafeArea(
      child: Padding(
        padding: const EdgeInsets.fromLTRB(AppSpacing.lg, 0, AppSpacing.lg, AppSpacing.lg),
        child: Column(
          mainAxisSize: MainAxisSize.min,
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            Text(AppStrings.budget, style: text.headlineSmall),
            AppSpacing.gapSm,
            Wrap(
              spacing: AppSpacing.xs,
              children: [
                for (final b in BudgetBand.values)
                  SelectPill(
                    label: b.label,
                    selected: form.budget == b,
                    onTap: () => ctrl.update((f) => f.copyWith(budget: b)),
                  ),
              ],
            ),
            AppSpacing.gapLg,
            Text(AppStrings.vehicle, style: text.headlineSmall),
            AppSpacing.gapSm,
            Wrap(
              spacing: AppSpacing.xs,
              runSpacing: AppSpacing.xs,
              children: [
                for (final v in VehicleType.values)
                  SelectPill(
                    label: v.label,
                    selected: form.vehicle == v,
                    onTap: () => ctrl.update((f) => f.copyWith(vehicle: v)),
                  ),
              ],
            ),
            AppSpacing.gapXl,
            PrimaryButton(label: AppStrings.done, onPressed: () => Navigator.pop(context)),
          ],
        ),
      ),
    );
  }
}
