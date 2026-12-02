import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:share_plus/share_plus.dart';

import '../../../../core/constants/app_strings.dart';
import '../../../../core/network/api_exception.dart';
import '../../../../core/theme/app_colors.dart';
import '../../../../core/theme/app_spacing.dart';
import '../../../../core/utils/formatters.dart';
import '../../../../core/widgets/controls.dart';
import '../../../../core/widgets/motion.dart';
import '../../../../core/widgets/state_views.dart';
import '../../../auth/presentation/providers/auth_controller.dart';
import '../../data/companion_repository.dart';
import '../providers/companion_providers.dart';
import '../providers/trips_providers.dart';
import '../widgets/expense_sheets.dart';

/// Group "hisaab": a budget card, the shortest settle-up plan, balances and every expense.
class ExpensesScreen extends ConsumerStatefulWidget {
  const ExpensesScreen({super.key, required this.tripId});
  final String tripId;

  @override
  ConsumerState<ExpensesScreen> createState() => _ExpensesScreenState();
}

class _ExpensesScreenState extends ConsumerState<ExpensesScreen> {
  bool _busy = false;

  String get _id => widget.tripId;

  Future<void> _run(Future<void> Function() call, {String? done}) async {
    setState(() => _busy = true);
    try {
      await call();
      refreshExpenses(ref, _id);
      if (mounted && done != null) showSnack(context, done);
    } on ApiException catch (e) {
      if (mounted) showSnack(context, e.message);
    } finally {
      if (mounted) setState(() => _busy = false);
    }
  }

  Future<void> _add(ExpenseSummary? summary) async {
    final me = ref.read(currentUserIdProvider);
    final people = summary?.people ?? [Person(userId: me, name: AppStrings.you)];
    final draft = await showAddExpenseSheet(context, people: people, meId: me);
    if (draft == null || !mounted) return;
    await _run(() => ref.read(companionRepositoryProvider).addExpense(_id, draft), done: AppStrings.expenseAdded);
  }

  Future<void> _settle(Transfer t) async {
    final method = await showSettleSheet(context, t);
    if (method == null || t.to.userId == null || !mounted) return;
    await _run(
      () => ref.read(companionRepositoryProvider).settle(
            _id,
            toUserId: t.to.userId!,
            fromUserId: t.from.userId,
            amount: t.amount,
            method: method,
          ),
      done: AppStrings.settlementSaved,
    );
  }

  Future<void> _delete(Expense e) async {
    final yes = await confirmDestructive(
      context,
      title: AppStrings.deleteExpense,
      body: AppStrings.deleteExpenseBody,
      action: AppStrings.delete,
    );
    if (!yes || !mounted) return;
    await _run(() => ref.read(companionRepositoryProvider).deleteExpense(_id, e.id));
  }

  void _share(String title, ExpenseSummary s) {
    final lines = [
      '${AppStrings.totalSpent}: ${Fmt.pkr(s.totalSpent)} (${AppStrings.perPerson(Fmt.pkr(s.perPerson))})',
      for (final t in s.settleUp) '• ${AppStrings.pays(t.from.name, t.to.name)} ${Fmt.pkr(t.amount)}',
      if (s.settleUp.isEmpty) AppStrings.allSettled,
    ].join('\n');
    SharePlus.instance.share(ShareParams(text: AppStrings.hisaabText(title, lines)));
  }

  @override
  Widget build(BuildContext context) {
    final summary = ref.watch(expenseSummaryProvider(_id));
    final expenses = ref.watch(tripExpensesProvider(_id));
    final title = ref.watch(tripControllerProvider(_id)).valueOrNull?.title ?? '';
    final text = Theme.of(context).textTheme;

    return Scaffold(
      floatingActionButton: FloatingActionButton.extended(
        heroTag: 'add-expense',
        backgroundColor: AppColors.marigold,
        foregroundColor: AppColors.ink,
        onPressed: _busy ? null : () => _add(summary.valueOrNull),
        icon: const Icon(Icons.add_rounded),
        label: const Text(AppStrings.addExpense),
      ),
      body: SafeArea(
        child: RefreshIndicator(
          onRefresh: () async {
            refreshExpenses(ref, _id);
            await ref.read(expenseSummaryProvider(_id).future);
          },
          child: ListView(
            padding: const EdgeInsets.fromLTRB(AppSpacing.lg, AppSpacing.lg, AppSpacing.lg, AppSizes.fabClearance),
            children: [
              Row(
                children: [
                  const RoundBackButton(),
                  const Spacer(),
                  if (summary.valueOrNull != null)
                    RoundIconButton(
                      icon: Icons.ios_share_rounded,
                      label: AppStrings.shareSummary,
                      onTap: () => _share(title, summary.value!),
                    ),
                ],
              ),
              if (_busy) const LinearProgressIndicator(),
              AppSpacing.gapSm,
              Text(AppStrings.expensesTitle, style: text.displaySmall),
              Text(title.isEmpty ? AppStrings.expensesBody : '$title · ${AppStrings.expensesBody}',
                  style: text.bodyMedium?.copyWith(color: AppColors.muted)),
              AppSpacing.gapLg,
              AsyncValueView(
                value: summary,
                onRetry: () => refreshExpenses(ref, _id),
                loading: const LoadingView(rows: 2, rowHeight: 120),
                data: (s) => _SummaryBlock(summary: s, meId: ref.watch(currentUserIdProvider), onSettle: _settle),
              ),
              AppSpacing.gapLg,
              AsyncValueView(
                value: expenses,
                onRetry: () => refreshExpenses(ref, _id),
                loading: const LoadingView(rows: 3),
                data: (list) => list.isEmpty
                    ? const Padding(
                        padding: EdgeInsets.only(top: AppSpacing.lg),
                        child: EmptyView(message: AppStrings.noExpenses, icon: Icons.receipt_long_rounded),
                      )
                    : Column(
                        children: [
                          for (final (i, e) in list.indexed)
                            Reveal(index: i.clamp(0, 8), child: _ExpenseTile(expense: e, onDelete: () => _delete(e))),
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

class _SummaryBlock extends StatelessWidget {
  const _SummaryBlock({required this.summary, required this.meId, required this.onSettle});
  final ExpenseSummary summary;
  final String? meId;
  final ValueChanged<Transfer> onSettle;

  @override
  Widget build(BuildContext context) {
    final text = Theme.of(context).textTheme;
    final s = summary;
    final white = text.bodyMedium?.copyWith(color: AppColors.white.withValues(alpha: 0.85));
    final (netLabel, netColor) = s.myNet > 0
        ? (AppStrings.youAreOwed, AppColors.tealSoft)
        : s.myNet < 0
            ? (AppStrings.youOwe, AppColors.marigold)
            : (AppStrings.youAreSquare, AppColors.white);

    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        Reveal(
          child: Container(
            padding: const EdgeInsets.all(AppSpacing.lg),
            decoration: BoxDecoration(color: AppColors.forestGreen, borderRadius: AppRadius.card),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(AppStrings.totalSpent, style: white),
                Text(Fmt.pkr(s.totalSpent), style: text.displayMedium?.copyWith(color: AppColors.white)),
                if (s.plannedBudget != null) ...[
                  AppSpacing.gapSm,
                  ClipRRect(
                    borderRadius: AppRadius.chip,
                    child: LinearProgressIndicator(
                      value: s.budgetFraction,
                      minHeight: 8,
                      backgroundColor: AppColors.white.withValues(alpha: 0.15),
                      color: s.overBudget ? AppColors.coral : AppColors.marigold,
                    ),
                  ),
                  AppSpacing.gapXs,
                  Text(
                    s.overBudget
                        ? AppStrings.overBudget
                        : '${s.budgetUsedPct ?? 0}% ${AppStrings.ofBudget(Fmt.pkr(s.plannedBudget!))}',
                    style: white,
                  ),
                ],
                AppSpacing.gapSm,
                Text(AppStrings.perPerson(Fmt.pkr(s.perPerson)), style: white),
                const Divider(color: AppColors.white, height: AppSpacing.xl, thickness: 0.2),
                Row(
                  children: [
                    Expanded(child: Text(netLabel, style: text.titleMedium?.copyWith(color: AppColors.white))),
                    if (s.myNet != 0)
                      Text(Fmt.pkr(s.myNet.abs()), style: text.titleLarge?.copyWith(color: netColor)),
                  ],
                ),
              ],
            ),
          ),
        ),
        AppSpacing.gapLg,
        Text(AppStrings.settleUp, style: text.titleLarge),
        AppSpacing.gapXs,
        if (s.settleUp.isEmpty)
          Text(AppStrings.allSettled, style: text.bodyMedium?.copyWith(color: AppColors.muted))
        else
          for (final t in s.settleUp)
            Card(
              margin: const EdgeInsets.only(bottom: AppSpacing.xs),
              child: ListTile(
                leading: const Icon(Icons.swap_horiz_rounded, color: AppColors.teal),
                title: Text(AppStrings.pays(t.from.userId == meId ? AppStrings.you : t.from.name,
                    t.to.userId == meId ? AppStrings.you : t.to.name)),
                subtitle: Text(Fmt.pkr(t.amount), style: text.titleMedium),
                trailing: TextButton(onPressed: () => onSettle(t), child: const Text(AppStrings.markPaid)),
              ),
            ),
        if (s.balances.length > 1) ...[
          AppSpacing.gapLg,
          Text(AppStrings.balances, style: text.titleLarge),
          AppSpacing.gapXs,
          for (final b in s.balances)
            ListTile(
              contentPadding: EdgeInsets.zero,
              leading: CircleAvatar(
                backgroundColor: AppColors.tealMist,
                child: Text(b.person.initial, style: text.titleMedium?.copyWith(color: AppColors.tealDeep)),
              ),
              title: Text(b.person.userId == meId ? AppStrings.you : b.person.name),
              subtitle: Text('${AppStrings.paidBy}: ${Fmt.pkr(b.paid)}'),
              trailing: Text(
                '${b.net > 0 ? '+' : b.net < 0 ? '−' : ''}${Fmt.pkr(b.net.abs())}',
                style: text.titleMedium?.copyWith(
                  color: b.net > 0 ? AppColors.success : (b.net < 0 ? AppColors.dangerText : AppColors.muted),
                ),
              ),
            ),
        ],
        if (s.byCategory.isNotEmpty) ...[
          AppSpacing.gapLg,
          Text(AppStrings.byCategory, style: text.titleLarge),
          AppSpacing.gapSm,
          for (final MapEntry(key: cat, value: amount) in s.byCategory.entries)
            Padding(
              padding: const EdgeInsets.only(bottom: AppSpacing.xs),
              child: Row(
                children: [
                  Icon(expenseIcon(cat), size: 20, color: AppColors.teal),
                  AppSpacing.gapXs,
                  SizedBox(width: 92, child: Text(expenseLabel(cat), style: text.bodyMedium)),
                  Expanded(
                    child: ClipRRect(
                      borderRadius: AppRadius.chip,
                      child: LinearProgressIndicator(
                        value: s.totalSpent == 0 ? 0 : amount / s.totalSpent,
                        minHeight: 10,
                        backgroundColor: AppColors.lightGrey,
                        color: AppColors.tealMid,
                      ),
                    ),
                  ),
                  AppSpacing.gapXs,
                  Text(Fmt.pkr(amount), style: text.labelMedium),
                ],
              ),
            ),
        ],
      ],
    );
  }
}

class _ExpenseTile extends StatelessWidget {
  const _ExpenseTile({required this.expense, required this.onDelete});
  final Expense expense;
  final VoidCallback onDelete;

  @override
  Widget build(BuildContext context) {
    final text = Theme.of(context).textTheme;
    final e = expense;
    return Card(
      margin: const EdgeInsets.only(bottom: AppSpacing.xs),
      child: ListTile(
        leading: CircleAvatar(
          backgroundColor: e.isSettlement ? AppColors.marigoldSoft : AppColors.tealMist,
          child: Icon(expenseIcon(e.category), color: e.isSettlement ? AppColors.warning : AppColors.teal),
        ),
        title: Text(e.title, maxLines: 1, overflow: TextOverflow.ellipsis),
        subtitle: Text(
          e.isSettlement ? '${AppStrings.settlement} · ${Fmt.date(e.spentOn)}' : AppStrings.paidByLine(e.paidBy.name, Fmt.date(e.spentOn)),
        ),
        trailing: Row(
          mainAxisSize: MainAxisSize.min,
          children: [
            Text(Fmt.pkr(e.amount), style: text.titleMedium),
            if (e.canDelete)
              IconButton(
                tooltip: AppStrings.deleteExpense,
                icon: const Icon(Icons.delete_outline_rounded, color: AppColors.muted),
                onPressed: onDelete,
              ),
          ],
        ),
      ),
    );
  }
}
