import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../../core/constants/api_endpoints.dart';
import '../../../core/constants/storage_keys.dart';
import '../../../core/network/api_client.dart';
import '../../../core/network/offline_first.dart';
import '../../../core/storage/local_cache.dart';
import '../../../shared/models/json.dart';

final companionRepositoryProvider = Provider<CompanionRepository>(
  (ref) => CompanionRepository(ref.watch(apiClientProvider), ref.watch(localCacheProvider)),
);

// ===================================================================== expenses
/// Mirrors the API's ExpenseCategory. `settlement` is a payment between members, not spending.
enum ExpenseCategory {
  fuel('fuel'),
  food('food'),
  stay('stay'),
  transport('transport'),
  tickets('tickets'),
  guide('guide'),
  shopping('shopping'),
  other('other'),
  settlement('settlement');

  const ExpenseCategory(this.api);
  final String api;

  static ExpenseCategory parse(String? v) => values.firstWhere((c) => c.api == v, orElse: () => other);

  /// Categories a traveller can pick when adding spending.
  static const spending = [fuel, food, stay, transport, tickets, guide, shopping, other];
}

enum SettleMethod {
  cash('cash'),
  jazzcash('jazzcash'),
  easypaisa('easypaisa'),
  bank('bank');

  const SettleMethod(this.api);
  final String api;
}

class Person {
  const Person({required this.userId, required this.name});
  final String? userId;
  final String name;

  String get initial => name.isEmpty ? '?' : name.substring(0, 1).toUpperCase();

  factory Person.fromJson(Json j) => Person(userId: j.strOrNull('user_id'), name: j.str('full_name'));
}

class ExpenseShare {
  const ExpenseShare(this.person, this.amount);
  final Person person;
  final int amount;

  factory ExpenseShare.fromJson(Json j) => ExpenseShare(Person.fromJson(j), j.integer('amount_pkr'));
}

class Expense {
  const Expense({
    required this.id,
    required this.title,
    required this.category,
    required this.amount,
    required this.spentOn,
    required this.paidBy,
    required this.shares,
    this.note,
    this.isSettlement = false,
    this.canDelete = false,
  });

  final String id, title;
  final ExpenseCategory category;
  final int amount;
  final DateTime spentOn;
  final Person paidBy;
  final List<ExpenseShare> shares;
  final String? note;
  final bool isSettlement, canDelete;

  factory Expense.fromJson(Json j) => Expense(
        id: j.str('id'),
        title: j.str('title'),
        category: ExpenseCategory.parse(j.strOrNull('category')),
        amount: j.integer('amount_pkr'),
        spentOn: j.date('spent_on'),
        paidBy: Person.fromJson(j.obj('paid_by')),
        shares: j.list('shares', ExpenseShare.fromJson),
        note: j.strOrNull('note'),
        isSettlement: j.boolean('is_settlement'),
        canDelete: j.boolean('can_delete'),
      );
}

class PersonBalance {
  const PersonBalance({required this.person, required this.paid, required this.owed, required this.net});
  final Person person;
  final int paid, owed, net;

  factory PersonBalance.fromJson(Json j) => PersonBalance(
        person: Person.fromJson(j),
        paid: j.integer('paid_pkr'),
        owed: j.integer('owed_pkr'),
        net: j.integer('net_pkr'),
      );
}

class Transfer {
  const Transfer({required this.from, required this.to, required this.amount});
  final Person from, to;
  final int amount;

  factory Transfer.fromJson(Json j) => Transfer(
        from: Person.fromJson(j.obj('from_person')),
        to: Person.fromJson(j.obj('to_person')),
        amount: j.integer('amount_pkr'),
      );
}

class ExpenseSummary {
  const ExpenseSummary({
    required this.totalSpent,
    required this.perPerson,
    required this.people,
    required this.byCategory,
    required this.balances,
    required this.settleUp,
    required this.myNet,
    this.plannedBudget,
    this.budgetUsedPct,
  });

  final int totalSpent, perPerson, myNet;
  final int? plannedBudget, budgetUsedPct;
  final List<Person> people;
  final Map<ExpenseCategory, int> byCategory;
  final List<PersonBalance> balances;
  final List<Transfer> settleUp;

  bool get overBudget => plannedBudget != null && totalSpent > plannedBudget!;

  /// 0..1 for a progress bar (capped).
  double get budgetFraction =>
      plannedBudget == null || plannedBudget == 0 ? 0 : (totalSpent / plannedBudget!).clamp(0, 1).toDouble();

  factory ExpenseSummary.fromJson(Json j) => ExpenseSummary(
        totalSpent: j.integer('total_spent_pkr'),
        perPerson: j.integer('per_person_pkr'),
        myNet: j.integer('my_net_pkr'),
        plannedBudget: (j['planned_budget_pkr'] as num?)?.toInt(),
        budgetUsedPct: (j['budget_used_pct'] as num?)?.toInt(),
        people: j.list('people', Person.fromJson),
        byCategory: {
          for (final c in j.list('by_category', (c) => c))
            ExpenseCategory.parse(c.strOrNull('category')): c.integer('amount_pkr'),
        },
        balances: j.list('balances', PersonBalance.fromJson),
        settleUp: j.list('settle_up', Transfer.fromJson),
      );
}

/// What the "Add expense" sheet sends.
class NewExpense {
  const NewExpense({
    required this.title,
    required this.amount,
    required this.category,
    this.paidByUserId,
    this.splitUserIds = const [],
    this.note,
  });

  final String title;
  final int amount;
  final ExpenseCategory category;
  final String? paidByUserId;

  /// Empty = split equally between everyone on the trip.
  final List<String> splitUserIds;
  final String? note;

  Json toJson() => {
        'title': title.trim(),
        'amount_pkr': amount,
        'category': category.api,
        if (paidByUserId != null) 'paid_by_user_id': paidByUserId,
        'split': 'equal',
        if (splitUserIds.isNotEmpty) 'split_user_ids': splitUserIds,
        if (note != null && note!.trim().isNotEmpty) 'note': note!.trim(),
      };
}

// ==================================================================== readiness
enum ReadinessVerdict {
  go('go'),
  caution('caution'),
  noGo('no_go');

  const ReadinessVerdict(this.api);
  final String api;

  static ReadinessVerdict parse(String? v) => values.firstWhere((x) => x.api == v, orElse: () => caution);
}

class ReadinessReason {
  const ReadinessReason({required this.level, required this.code, required this.message});
  final ReadinessVerdict level; // info is mapped to go
  final String code, message;

  bool get isInfo => level == ReadinessVerdict.go;

  factory ReadinessReason.fromJson(Json j) => ReadinessReason(
        level: j.str('level') == 'info' ? ReadinessVerdict.go : ReadinessVerdict.parse(j.str('level')),
        code: j.str('code'),
        message: j.str('message'),
      );
}

class PackItem {
  const PackItem({required this.key, required this.label, this.why, this.qty, this.essential = false});
  final String key, label;
  final String? why;
  final int? qty;
  final bool essential;

  factory PackItem.fromJson(Json j) => PackItem(
        key: j.str('key'),
        label: j.str('label'),
        why: j.strOrNull('why'),
        qty: (j['qty'] as num?)?.toInt(),
        essential: j.boolean('essential'),
      );
}

class PackSection {
  const PackSection({required this.key, required this.title, required this.items});
  final String key, title;
  final List<PackItem> items;

  factory PackSection.fromJson(Json j) =>
      PackSection(key: j.str('key'), title: j.str('title'), items: j.list('items', PackItem.fromJson));
}

class TripReadiness {
  const TripReadiness({
    required this.verdict,
    required this.headline,
    required this.reasons,
    required this.packing,
    required this.safetyTips,
    required this.forecastAvailable,
    this.minTempC,
    this.snowExpected = false,
  });

  final ReadinessVerdict verdict;
  final String headline;
  final List<ReadinessReason> reasons;
  final List<PackSection> packing;
  final List<String> safetyTips;
  final bool forecastAvailable, snowExpected;
  final double? minTempC;

  Iterable<PackItem> get allItems => packing.expand((s) => s.items);

  factory TripReadiness.fromJson(Json j) => TripReadiness(
        verdict: ReadinessVerdict.parse(j.strOrNull('verdict')),
        headline: j.str('headline'),
        reasons: j.list('reasons', ReadinessReason.fromJson),
        packing: j.list('packing', PackSection.fromJson),
        safetyTips: j.strings('safety_tips'),
        forecastAvailable: j.boolean('forecast_available'),
        minTempC: j.dblOrNull('min_temp_c'),
        snowExpected: j.boolean('snow_expected'),
      );
}

// =================================================================== repository
/// Trip companions: shared expenses, settle-up and the readiness check. Reads are offline-first.
class CompanionRepository {
  CompanionRepository(this._api, this._cache);
  final ApiClient _api;
  final LocalCache _cache;

  OfflineFirst get _offline => OfflineFirst(_cache);

  Future<List<Expense>> expenses(String tripId) => _offline.fetch(
        key: StorageKeys.cacheExpenses(tripId),
        remote: () => _api.get<List<dynamic>>(ApiEndpoints.tripExpenses(tripId)),
        parse: (j) => ((j as List<dynamic>?) ?? const []).cast<Json>().map(Expense.fromJson).toList(),
      );

  Future<ExpenseSummary> summary(String tripId) => _offline.fetch(
        key: StorageKeys.cacheExpenseSummary(tripId),
        remote: () => _api.get<Json>(ApiEndpoints.tripExpenseSummary(tripId)),
        parse: (j) => ExpenseSummary.fromJson(j! as Json),
      );

  Future<Expense> addExpense(String tripId, NewExpense e) async =>
      Expense.fromJson(await _api.post<Json>(ApiEndpoints.tripExpenses(tripId), body: e.toJson()));

  Future<void> deleteExpense(String tripId, String expenseId) =>
      _api.delete(ApiEndpoints.tripExpense(tripId, expenseId));

  Future<Expense> settle(
    String tripId, {
    required String toUserId,
    required int amount,
    String? fromUserId,
    SettleMethod method = SettleMethod.cash,
  }) async =>
      Expense.fromJson(await _api.post<Json>(
        ApiEndpoints.tripSettlements(tripId),
        body: {
          'to_user_id': toUserId,
          'amount_pkr': amount,
          if (fromUserId != null) 'from_user_id': fromUserId,
          'method': method.api,
        },
      ));

  Future<TripReadiness> readiness(String tripId) => _offline.fetch(
        key: StorageKeys.cacheReadiness(tripId),
        remote: () => _api.get<Json>(ApiEndpoints.tripReadiness(tripId)),
        parse: (j) => TripReadiness.fromJson(j! as Json),
      );

  Set<String> packed(String tripId) => _cache.packingChecked(tripId);

  Future<void> setPacked(String tripId, Set<String> keys) => _cache.savePackingChecked(tripId, keys);
}
