import 'package:flutter/material.dart';
import 'package:flutter/services.dart';

import '../../../../core/constants/app_strings.dart';
import '../../../../core/theme/app_colors.dart';
import '../../../../core/theme/app_spacing.dart';
import '../../../../core/utils/formatters.dart';
import '../../../../core/widgets/controls.dart';
import '../../../../core/widgets/primary_button.dart';
import '../../data/companion_repository.dart';

/// Icon for each expense category (one place, so lists and charts agree).
IconData expenseIcon(ExpenseCategory c) => switch (c) {
      ExpenseCategory.fuel => Icons.local_gas_station_rounded,
      ExpenseCategory.food => Icons.restaurant_rounded,
      ExpenseCategory.stay => Icons.hotel_rounded,
      ExpenseCategory.transport => Icons.directions_car_filled_rounded,
      ExpenseCategory.tickets => Icons.confirmation_number_rounded,
      ExpenseCategory.guide => Icons.hiking_rounded,
      ExpenseCategory.shopping => Icons.shopping_bag_rounded,
      ExpenseCategory.other => Icons.receipt_long_rounded,
      ExpenseCategory.settlement => Icons.handshake_rounded,
    };

String expenseLabel(ExpenseCategory c) => AppStrings.expenseCategoryLabels[c.api] ?? c.api;

/// Bottom sheet that collects a new expense. Returns null when dismissed.
Future<NewExpense?> showAddExpenseSheet(
  BuildContext context, {
  required List<Person> people,
  required String? meId,
}) =>
    showModalBottomSheet<NewExpense>(
      context: context,
      isScrollControlled: true,
      showDragHandle: true,
      backgroundColor: AppColors.snow,
      builder: (_) => _AddExpenseSheet(people: people, meId: meId),
    );

class _AddExpenseSheet extends StatefulWidget {
  const _AddExpenseSheet({required this.people, required this.meId});
  final List<Person> people;
  final String? meId;

  @override
  State<_AddExpenseSheet> createState() => _AddExpenseSheetState();
}

class _AddExpenseSheetState extends State<_AddExpenseSheet> {
  final _form = GlobalKey<FormState>();
  final _title = TextEditingController();
  final _amount = TextEditingController();
  final _note = TextEditingController();
  var _category = ExpenseCategory.food;
  String? _payer;
  late Set<String> _split;

  List<Person> get _known => widget.people.where((p) => p.userId != null).toList();

  @override
  void initState() {
    super.initState();
    _payer = widget.meId ?? _known.firstOrNull?.userId;
    _split = {for (final p in _known) p.userId!};
  }

  @override
  void dispose() {
    _title.dispose();
    _amount.dispose();
    _note.dispose();
    super.dispose();
  }

  int? get _amountValue => int.tryParse(_amount.text.replaceAll(',', '').trim());

  void _submit() {
    if (!_form.currentState!.validate()) return;
    if (_split.isEmpty) {
      showSnack(context, AppStrings.pickOne);
      return;
    }
    final everyone = _split.length == _known.length;
    Navigator.pop(
      context,
      NewExpense(
        title: _title.text,
        amount: _amountValue!,
        category: _category,
        paidByUserId: _payer,
        splitUserIds: everyone ? const [] : _split.toList(),
        note: _note.text,
      ),
    );
  }

  String _name(Person p) => p.userId == widget.meId ? AppStrings.you : p.name;

  @override
  Widget build(BuildContext context) {
    final text = Theme.of(context).textTheme;
    final amount = _amountValue;
    final each = amount != null && _split.isNotEmpty ? (amount / _split.length).round() : null;
    return Padding(
      padding: EdgeInsets.only(
        left: AppSpacing.lg,
        right: AppSpacing.lg,
        bottom: MediaQuery.viewInsetsOf(context).bottom + AppSpacing.lg,
      ),
      child: Form(
        key: _form,
        child: ListView(
          shrinkWrap: true,
          children: [
            Text(AppStrings.addExpense, style: text.headlineSmall),
            AppSpacing.gapMd,
            TextFormField(
              controller: _title,
              autofocus: true,
              maxLength: 120,
              textCapitalization: TextCapitalization.sentences,
              decoration: const InputDecoration(labelText: AppStrings.expenseTitle, hintText: AppStrings.expenseTitleHint),
              validator: (v) => (v ?? '').trim().isEmpty ? AppStrings.required : null,
            ),
            TextFormField(
              controller: _amount,
              keyboardType: TextInputType.number,
              inputFormatters: [FilteringTextInputFormatter.digitsOnly, LengthLimitingTextInputFormatter(7)],
              decoration: const InputDecoration(labelText: AppStrings.amountPkr, prefixText: 'Rs '),
              onChanged: (_) => setState(() {}),
              validator: (_) => (_amountValue ?? 0) <= 0 ? AppStrings.amountInvalid : null,
            ),
            AppSpacing.gapMd,
            Wrap(
              spacing: AppSpacing.xs,
              runSpacing: AppSpacing.xs,
              children: [
                for (final c in ExpenseCategory.spending)
                  ChoiceChip(
                    avatar: Icon(expenseIcon(c), size: 18),
                    label: Text(expenseLabel(c)),
                    selected: _category == c,
                    onSelected: (_) => setState(() => _category = c),
                  ),
              ],
            ),
            if (_known.length > 1) ...[
              AppSpacing.gapMd,
              DropdownButtonFormField<String>(
                initialValue: _payer,
                decoration: const InputDecoration(labelText: AppStrings.paidBy),
                items: [for (final p in _known) DropdownMenuItem(value: p.userId, child: Text(_name(p)))],
                onChanged: (v) => setState(() => _payer = v),
              ),
              AppSpacing.gapMd,
              Text(AppStrings.splitBetween, style: text.titleSmall),
              AppSpacing.gapXs,
              Wrap(
                spacing: AppSpacing.xs,
                children: [
                  for (final p in _known)
                    FilterChip(
                      label: Text(_name(p)),
                      selected: _split.contains(p.userId),
                      onSelected: (on) => setState(() => on ? _split.add(p.userId!) : _split.remove(p.userId)),
                    ),
                ],
              ),
              if (each != null)
                Padding(
                  padding: const EdgeInsets.only(top: AppSpacing.xs),
                  child: Text(AppStrings.perPerson(Fmt.pkr(each)), style: text.bodySmall),
                ),
            ],
            TextFormField(
              controller: _note,
              maxLength: 300,
              decoration: const InputDecoration(labelText: AppStrings.note),
            ),
            AppSpacing.gapMd,
            PrimaryButton(label: AppStrings.addExpense, icon: Icons.add_rounded, onPressed: _submit),
          ],
        ),
      ),
    );
  }
}

/// Asks how a settle-up transfer was paid. Returns null when dismissed.
Future<SettleMethod?> showSettleSheet(BuildContext context, Transfer t) => showModalBottomSheet<SettleMethod>(
      context: context,
      showDragHandle: true,
      backgroundColor: AppColors.snow,
      builder: (c) {
        final text = Theme.of(c).textTheme;
        return SafeArea(
          child: Padding(
            padding: const EdgeInsets.fromLTRB(AppSpacing.lg, 0, AppSpacing.lg, AppSpacing.lg),
            child: Column(
              mainAxisSize: MainAxisSize.min,
              crossAxisAlignment: CrossAxisAlignment.stretch,
              children: [
                Text(AppStrings.settledText(t.from.name, t.to.name, Fmt.pkr(t.amount)), style: text.titleLarge),
                AppSpacing.gapSm,
                Text(AppStrings.paidVia, style: text.bodyMedium),
                AppSpacing.gapSm,
                Wrap(
                  spacing: AppSpacing.xs,
                  runSpacing: AppSpacing.xs,
                  children: [
                    for (final m in SettleMethod.values)
                      SelectPill(
                        label: AppStrings.settleMethodLabels[m.api] ?? m.api,
                        selected: false,
                        onTap: () => Navigator.pop(c, m),
                      ),
                  ],
                ),
              ],
            ),
          ),
        );
      },
    );
