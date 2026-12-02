import 'dart:io';

import 'package:flutter/material.dart' hide Badge;
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:unmapped/core/constants/app_strings.dart';
import 'package:unmapped/core/constants/storage_keys.dart';
import 'package:unmapped/core/network/api_client.dart';
import 'package:unmapped/core/network/api_exception.dart';
import 'package:unmapped/core/storage/local_cache.dart';
import 'package:unmapped/features/account/data/achievements_repository.dart';
import 'package:unmapped/features/account/presentation/screens/achievements_screen.dart';
import 'package:unmapped/features/auth/presentation/providers/auth_controller.dart';
import 'package:unmapped/features/trips/data/companion_repository.dart';
import 'package:unmapped/features/trips/data/trip_models.dart';
import 'package:unmapped/features/trips/presentation/providers/companion_providers.dart';
import 'package:unmapped/features/trips/presentation/providers/trips_providers.dart';
import 'package:unmapped/features/trips/presentation/screens/expenses_screen.dart';
import 'package:unmapped/features/trips/presentation/screens/readiness_screen.dart';

import 'helpers/fake_api.dart';

const _summary = {
  'trip_id': 't1',
  'currency': 'PKR',
  'total_spent_pkr': 12000,
  'planned_budget_pkr': 30000,
  'budget_used_pct': 40,
  'per_person_pkr': 4000,
  'people': [
    {'user_id': 'a', 'full_name': 'Ali'},
    {'user_id': 'b', 'full_name': 'Bilal'},
    {'user_id': 'c', 'full_name': 'Chanda'},
  ],
  'by_category': [
    {'category': 'stay', 'amount_pkr': 9000},
    {'category': 'food', 'amount_pkr': 3000},
  ],
  'balances': [
    {'user_id': 'a', 'full_name': 'Ali', 'paid_pkr': 9000, 'owed_pkr': 4000, 'net_pkr': 5000},
    {'user_id': 'b', 'full_name': 'Bilal', 'paid_pkr': 3000, 'owed_pkr': 4000, 'net_pkr': -1000},
    {'user_id': 'c', 'full_name': 'Chanda', 'paid_pkr': 0, 'owed_pkr': 4000, 'net_pkr': -4000},
  ],
  'settle_up': [
    {
      'from_person': {'user_id': 'c', 'full_name': 'Chanda'},
      'to_person': {'user_id': 'a', 'full_name': 'Ali'},
      'amount_pkr': 4000,
    },
  ],
  'my_net_pkr': -4000,
};

const _expense = {
  'id': 'e1',
  'trip_id': 't1',
  'title': 'Hotel in Kalam',
  'category': 'stay',
  'amount_pkr': 9000,
  'spent_on': '2027-01-05',
  'paid_by': {'user_id': 'a', 'full_name': 'Ali'},
  'shares': [
    {'user_id': 'a', 'full_name': 'Ali', 'amount_pkr': 3000},
    {'user_id': 'b', 'full_name': 'Bilal', 'amount_pkr': 3000},
    {'user_id': 'c', 'full_name': 'Chanda', 'amount_pkr': 3000},
  ],
  'is_settlement': false,
  'can_delete': true,
};

const _readiness = {
  'trip_id': 't1',
  'verdict': 'no_go',
  'headline': 'Do not travel on this plan right now.',
  'reasons': [
    {'level': 'no_go', 'code': 'heavy_snow_no_4x4', 'message': 'Heavy snow is forecast.'},
    {'level': 'info', 'code': 'fuel', 'message': 'Fill the tank.'},
  ],
  'packing': [
    {
      'key': 'documents',
      'title': 'Documents & money',
      'items': [
        {'key': 'cnic', 'label': 'CNIC', 'essential': true},
        {'key': 'cash', 'label': 'Cash in small notes', 'why': 'ATMs are rare'},
      ],
    },
    {
      'key': 'clothing',
      'title': 'Clothing',
      'items': [
        {'key': 'socks', 'label': 'Socks (pairs)', 'qty': 8},
      ],
    },
  ],
  'safety_tips': ['Keep the exhaust pipe clear of snow at all times.'],
  'min_temp_c': -7.4,
  'snow_expected': true,
  'forecast_available': true,
  'generated_at': '2027-01-01T00:00:00Z',
};

const _achievements = {
  'level': 'Explorer',
  'next_level': 'Pathfinder',
  'badges_to_next_level': 2,
  'earned': 4,
  'total': 15,
  'stats': {'checkins': 3},
  'badges': [
    {
      'key': 'first_steps',
      'title': 'First Steps',
      'description': 'Check in at your first place.',
      'icon': 'flag',
      'group': 'explore',
      'progress': 1,
      'target': 1,
      'earned': true,
    },
    {
      'key': 'pathfinder',
      'title': 'Pathfinder',
      'description': 'Visit 5 verified hidden spots.',
      'icon': 'travel_explore',
      'group': 'hidden',
      'progress': 2,
      'target': 5,
      'earned': false,
    },
  ],
};

/// Packing ticks kept in memory: real Hive writes never finish inside testWidgets' fake clock.
class _MemoryCompanionRepo extends CompanionRepository {
  _MemoryCompanionRepo(FakeAdapter api) : super(fakeClient(api), LocalCache());
  final packedByTrip = <String, Set<String>>{};

  @override
  Set<String> packed(String tripId) => packedByTrip[tripId] ?? <String>{};

  @override
  Future<void> setPacked(String tripId, Set<String> keys) async => packedByTrip[tripId] = keys;
}

/// A trip that is "offline with nothing cached": screens fall back to an empty title.
class _NoTripController extends TripController {
  @override
  Future<Trip> build(String arg) => Future.error(const ApiException('offline'));
}

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();

  group('models', () {
    test('ExpenseSummary parses balances, settle-up and budget', () {
      final s = ExpenseSummary.fromJson(Map<String, dynamic>.from(_summary));
      expect(s.totalSpent, 12000);
      expect(s.budgetFraction, closeTo(0.4, 1e-9));
      expect(s.overBudget, isFalse);
      expect(s.byCategory.keys.first, ExpenseCategory.stay);
      expect(s.settleUp.single.from.name, 'Chanda');
      expect(s.balances.map((b) => b.net), [5000, -1000, -4000]);
    });

    test('Expense parses and unknown categories fall back to other', () {
      final e = Expense.fromJson(Map<String, dynamic>.from(_expense));
      expect(e.category, ExpenseCategory.stay);
      expect(e.shares.fold<int>(0, (a, s) => a + s.amount), e.amount);
      expect(ExpenseCategory.parse('yacht'), ExpenseCategory.other);
    });

    test('NewExpense omits the split list when everyone shares', () {
      const all = NewExpense(title: ' Petrol ', amount: 3000, category: ExpenseCategory.fuel);
      expect(all.toJson(), {'title': 'Petrol', 'amount_pkr': 3000, 'category': 'fuel', 'split': 'equal'});
      const some = NewExpense(title: 'Chai', amount: 200, category: ExpenseCategory.food, splitUserIds: ['a', 'b']);
      expect(some.toJson()['split_user_ids'], ['a', 'b']);
    });

    test('TripReadiness maps info reasons and counts items', () {
      final r = TripReadiness.fromJson(Map<String, dynamic>.from(_readiness));
      expect(r.verdict, ReadinessVerdict.noGo);
      expect(r.reasons.last.isInfo, isTrue);
      expect(r.allItems.length, 3);
      expect(r.allItems.last.qty, 8);
    });

    test('Achievements groups badges in API order', () {
      final a = Achievements.fromJson(Map<String, dynamic>.from(_achievements));
      expect(a.byGroup.keys, ['explore', 'hidden']);
      expect(a.badges.last.fraction, closeTo(0.4, 1e-9));
    });

    test('tripCentre averages stop coordinates', () {
      expect(tripCentre(const []), isNull);
      final c = tripCentre(const [(lat: 34.0, lng: 72.0), (lat: 36.0, lng: 74.0)])!;
      expect(c.lat, 35.0);
      expect(c.lng, 73.0);
    });
  });

  group('CompanionRepository', () {
    late Directory dir;
    late FakeAdapter api;
    late CompanionRepository repo;

    setUp(() async {
      dir = await initTestCache();
      api = FakeAdapter();
      repo = CompanionRepository(fakeClient(api), LocalCache());
    });

    tearDown(() => closeTestCache(dir));

    test('summary is served from cache when offline', () async {
      api.on('GET', '/trips/t1/expenses/summary', _summary);
      expect((await repo.summary('t1')).myNet, -4000);
      api.offline = true;
      expect((await repo.summary('t1')).totalSpent, 12000);
      await expectLater(repo.expenses('t1'), throwsA(isA<ApiException>()));
    });

    test('add, settle and delete hit the right endpoints', () async {
      api.on('POST', '/trips/t1/expenses', _expense);
      api.on('POST', '/trips/t1/settlements', {..._expense, 'category': 'settlement', 'is_settlement': true});
      api.on('DELETE', '/trips/t1/expenses/e1', null, status: 204);

      final added = await repo.addExpense('t1', const NewExpense(title: 'Hotel', amount: 9000, category: ExpenseCategory.stay));
      expect(added.id, 'e1');
      final paid = await repo.settle('t1', toUserId: 'a', fromUserId: 'c', amount: 4000, method: SettleMethod.jazzcash);
      expect(paid.isSettlement, isTrue);
      expect(api.calls[1].body, {'to_user_id': 'a', 'amount_pkr': 4000, 'from_user_id': 'c', 'method': 'jazzcash'});
      await repo.deleteExpense('t1', 'e1');
      expect(api.calls.last.method, 'DELETE');
    });

    test('packing ticks persist on the device and clear on logout', () async {
      await repo.setPacked('t1', {'cnic', 'cash'});
      expect(repo.packed('t1'), {'cnic', 'cash'});
      expect(repo.packed('t2'), isEmpty);
      await LocalCache().clearAccountData();
      expect(repo.packed('t1'), isEmpty);
      expect(StorageKeys.packingChecked('t1'), 'packing:t1');
    });
  });

  group('screens', () {
    late Directory dir;
    late FakeAdapter api;
    late _MemoryCompanionRepo repo;

    setUp(() async {
      dir = await initTestCache();
      api = FakeAdapter();
      repo = _MemoryCompanionRepo(api);
    });

    tearDown(() => closeTestCache(dir));

    Widget app(Widget home, {List<Override> overrides = const []}) => ProviderScope(
          overrides: [
            apiClientProvider.overrideWithValue(fakeClient(api)),
            companionRepositoryProvider.overrideWithValue(repo),
            currentUserIdProvider.overrideWithValue('c'),
            tripControllerProvider.overrideWith(_NoTripController.new),
            ...overrides,
          ],
          child: MaterialApp(home: home),
        );

    testWidgets('ExpensesScreen shows budget, settle-up and expenses', (t) async {
      await t.pumpWidget(app(
        const ExpensesScreen(tripId: 't1'),
        overrides: [
          expenseSummaryProvider('t1').overrideWith((_) async => ExpenseSummary.fromJson(Map.from(_summary))),
          tripExpensesProvider('t1').overrideWith((_) async => [Expense.fromJson(Map.from(_expense))]),
        ],
      ));
      await t.pumpAndSettle();
      expect(find.text(AppStrings.expensesTitle), findsOneWidget);
      expect(find.text(AppStrings.pays(AppStrings.you, 'Ali')), findsOneWidget); // 'c' is me
      expect(find.text(AppStrings.markPaid), findsOneWidget);
      await t.scrollUntilVisible(find.text('Hotel in Kalam'), 300);
      expect(find.text('Hotel in Kalam'), findsOneWidget);
    });

    testWidgets('ExpensesScreen empty state', (t) async {
      final empty = Map<String, dynamic>.from(_summary)
        ..['settle_up'] = <Object>[]
        ..['total_spent_pkr'] = 0
        ..['by_category'] = <Object>[];
      await t.pumpWidget(app(
        const ExpensesScreen(tripId: 't1'),
        overrides: [
          expenseSummaryProvider('t1').overrideWith((_) async => ExpenseSummary.fromJson(empty)),
          tripExpensesProvider('t1').overrideWith((_) async => <Expense>[]),
        ],
      ));
      await t.pumpAndSettle();
      expect(find.text(AppStrings.allSettled), findsOneWidget);
      await t.scrollUntilVisible(find.text(AppStrings.noExpenses), 300);
      expect(find.text(AppStrings.noExpenses), findsOneWidget);
    });

    testWidgets('ReadinessScreen shows the verdict and ticks items', (t) async {
      await t.pumpWidget(app(
        const ReadinessScreen(tripId: 't1'),
        overrides: [
          tripReadinessProvider('t1').overrideWith((_) async => TripReadiness.fromJson(Map.from(_readiness))),
        ],
      ));
      await t.pumpAndSettle();
      expect(find.text(AppStrings.verdictNoGo), findsOneWidget);
      expect(find.text(AppStrings.packedCount(0, 3)), findsOneWidget);
      await t.scrollUntilVisible(find.text('CNIC'), 200);
      await t.tap(find.text('CNIC'));
      await t.pumpAndSettle();
      expect(find.text(AppStrings.packedCount(1, 3)), findsOneWidget);
      expect(repo.packed('t1'), {'cnic'});
    });

    testWidgets('AchievementsScreen shows level and badges', (t) async {
      await t.pumpWidget(app(
        const AchievementsScreen(),
        overrides: [achievementsProvider.overrideWith((_) async => Achievements.fromJson(Map.from(_achievements)))],
      ));
      await t.pumpAndSettle();
      expect(find.text('Explorer'), findsWidgets);
      expect(find.text('First Steps'), findsOneWidget);
      expect(find.text(AppStrings.earned), findsOneWidget);
      expect(find.text(AppStrings.progressOf(2, 5)), findsOneWidget);
    });
  });
}
