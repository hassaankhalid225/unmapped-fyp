import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../data/companion_repository.dart';
import '../../domain/prayer_times.dart';
import 'trips_providers.dart';

// ------------------------------------------------------------------- expenses
final tripExpensesProvider = FutureProvider.autoDispose.family<List<Expense>, String>(
  (ref, tripId) => ref.watch(companionRepositoryProvider).expenses(tripId),
);

final expenseSummaryProvider = FutureProvider.autoDispose.family<ExpenseSummary, String>(
  (ref, tripId) => ref.watch(companionRepositoryProvider).summary(tripId),
);

/// Re-reads both the list and the summary after any change.
void refreshExpenses(WidgetRef ref, String tripId) {
  ref.invalidate(tripExpensesProvider(tripId));
  ref.invalidate(expenseSummaryProvider(tripId));
}

// ------------------------------------------------------------------ readiness
final tripReadinessProvider = FutureProvider.autoDispose.family<TripReadiness, String>(
  (ref, tripId) => ref.watch(companionRepositoryProvider).readiness(tripId),
);

/// Ticked packing items for a trip, saved on the device right away (works offline).
final packedItemsProvider = NotifierProvider.autoDispose.family<PackedItems, Set<String>, String>(PackedItems.new);

class PackedItems extends AutoDisposeFamilyNotifier<Set<String>, String> {
  @override
  Set<String> build(String arg) => ref.read(companionRepositoryProvider).packed(arg);

  Future<void> toggle(String key) async {
    final next = {...state};
    next.contains(key) ? next.remove(key) : next.add(key);
    state = next;
    await ref.read(companionRepositoryProvider).setPacked(arg, next);
  }

  Future<void> clear() async {
    state = <String>{};
    await ref.read(companionRepositoryProvider).setPacked(arg, state);
  }
}

// -------------------------------------------------------------- prayer times
/// Where the trip happens: the centre of all its stops (prayer times barely change within a
/// valley). Null when the itinerary is empty.
({double lat, double lng})? tripCentre(Iterable<({double lat, double lng})> points) {
  final list = points.toList();
  if (list.isEmpty) return null;
  final lat = list.map((p) => p.lat).reduce((a, b) => a + b) / list.length;
  final lng = list.map((p) => p.lng).reduce((a, b) => a + b) / list.length;
  return (lat: lat, lng: lng);
}

/// Salah times for every day of the trip, computed on the device (no network).
final tripPrayerDaysProvider = Provider.autoDispose.family<AsyncValue<List<PrayerDay>>, String>((ref, tripId) {
  return ref.watch(tripControllerProvider(tripId)).whenData((trip) {
    final centre = tripCentre(trip.allStops.map((s) => (lat: s.place.lat, lng: s.place.lng)));
    if (centre == null) return const <PrayerDay>[];
    return [
      for (var d = 0; d < trip.days; d++)
        PrayerTimes.forDay(trip.startDate.add(Duration(days: d)), centre.lat, centre.lng),
    ];
  });
});
