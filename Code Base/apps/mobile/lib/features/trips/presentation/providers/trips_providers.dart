import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../../../core/constants/app_constants.dart';
import '../../../../core/constants/app_enums.dart';
import '../../../../core/constants/app_strings.dart';
import '../../../../core/storage/local_cache.dart';
import '../../../../core/utils/location.dart';
import '../../../auth/presentation/providers/auth_controller.dart';
import '../../../offline/data/offline_tiles.dart';
import '../../data/hazards_repository.dart';
import '../../data/social_repository.dart';
import '../../data/trip_models.dart';
import '../../data/trips_repository.dart';

/// The traveller's trips (GET /trips). Resets when the account changes.
final myTripsProvider = FutureProvider<List<TripListItem>>((ref) {
  if (ref.watch(currentUserIdProvider) == null) return Future.value(const []);
  return ref.watch(tripsRepositoryProvider).list();
});

/// Ids of trips downloaded for offline use. Updates live as trips are saved/removed.
final offlineTripIdsProvider = Provider<Set<String>>((ref) {
  final cache = ref.watch(localCacheProvider);
  final changes = cache.offlineTripChanges;
  void listener() => ref.invalidateSelf();
  changes.addListener(listener);
  ref.onDispose(() => changes.removeListener(listener));
  return cache.offlineTripIds.toSet();
});

/// Downloaded trips, read straight from Hive (no network needed).
final offlineTripsProvider = Provider<List<Trip>>((ref) {
  ref.watch(offlineTripIdsProvider);
  return ref.watch(tripsRepositoryProvider).offlineTrips();
});

/// One trip + its actions (re-route, versions, download). Keyed by trip id.
final tripControllerProvider =
    AsyncNotifierProvider.autoDispose.family<TripController, Trip, String>(TripController.new);

class TripController extends AutoDisposeFamilyAsyncNotifier<Trip, String> {
  TripsRepository get _repo => ref.read(tripsRepositoryProvider);

  @override
  Future<Trip> build(String arg) => _repo.get(arg);

  Future<void> _replace(Future<Trip> call) async {
    final trip = await call;
    state = AsyncData(trip);
    ref.invalidate(myTripsProvider);
  }

  /// The server re-plans; throws ApiException (e.g. offline) so the screen can explain.
  Future<void> reroute(RerouteRequest req) => _replace(_repo.reroute(arg, req));

  Future<List<TripVersion>> versions() => _repo.versions(arg);

  Future<void> restore(int version) => _replace(_repo.restore(arg, version));

  Future<void> rename(String title) => _replace(_repo.rename(arg, title));

  Future<void> deleteTrip() async {
    await _repo.delete(arg);
    ref.invalidate(myTripsProvider);
  }

  /// Saves the offline bundle, and map tiles when the tile host allows prefetching.
  Future<void> downloadOffline() async {
    final bundle = await _repo.downloadOffline(arg);
    state = AsyncData(bundle.trip);
    if (bundle.tileBbox.length == 4) {
      await ref.read(offlineTilesProvider).prefetch(bundle.tileBbox, bundle.minZoom, bundle.maxZoom);
    }
  }

  Future<void> removeOffline() => _repo.removeOffline(arg);
}

/// Locked place ids per trip (UI state for the re-route sheet).
final lockedPlacesProvider = StateProvider.autoDispose.family<Set<String>, String>((_, __) => <String>{});

/// Active hazard alerts inside a region's bounding box.
final regionAlertsProvider = FutureProvider.autoDispose.family<List<HazardAlert>, Region>((ref, region) {
  final bbox = region.bboxParam;
  if (bbox == null) return Future.value(const []);
  return ref.watch(hazardsRepositoryProvider).active(bbox);
});

// ------------------------------------------------------------------ social
final familySharesProvider = FutureProvider.autoDispose.family<List<FamilyShare>, String>(
  (ref, tripId) => ref.watch(socialRepositoryProvider).shares(tripId),
);

/// The live share for a trip, if any.
final liveShareProvider = FutureProvider.autoDispose.family<FamilyShare?, String>((ref, tripId) async {
  final shares = await ref.watch(familySharesProvider(tripId).future);
  return shares.where((s) => s.isLive).firstOrNull;
});

final tripMembersProvider = FutureProvider.autoDispose.family<List<TripMember>, String>(
  (ref, tripId) => ref.watch(socialRepositoryProvider).members(tripId),
);

final tripPhotosProvider = FutureProvider.autoDispose.family<List<TripPhoto>, String>(
  (ref, tripId) => ref.watch(socialRepositoryProvider).photos(tripId),
);

/// Photos from every trip, newest first (the profile album).
final allTripPhotosProvider = FutureProvider.autoDispose<List<TripPhoto>>((ref) async {
  final trips = await ref.watch(myTripsProvider.future);
  final repo = ref.watch(socialRepositoryProvider);
  final perTrip = await Future.wait(trips.map((t) => repo.photos(t.id)));
  return perTrip.expand((p) => p).toList()
    ..sort((a, b) => (b.createdAt ?? DateTime(0)).compareTo(a.createdAt ?? DateTime(0)));
});

// --------------------------------------------------------------- plan form
/// Plan-trip form.
class PlanForm {
  const PlanForm({
    this.region,
    this.startLat = AppConstants.pakistanCenterLat,
    this.startLng = AppConstants.pakistanCenterLng,
    this.startLabel = AppConstants.defaultStartLabel,
    required this.startDate,
    this.days = AppConstants.defaultTripDays,
    this.pace = Pace.normal,
    this.interests = const {PlaceCategory.viewpoint, PlaceCategory.lake, PlaceCategory.waterfall},
    this.budget = BudgetBand.mid,
    this.vehicle = VehicleType.car,
  });

  final Region? region;
  final double startLat;
  final double startLng;
  final String startLabel;
  final DateTime startDate;
  final int days;
  final Pace pace;
  final Set<PlaceCategory> interests;
  final BudgetBand budget;
  final VehicleType vehicle;

  bool get isValid => region != null && interests.isNotEmpty;

  PlanForm copyWith({
    Region? region,
    double? startLat,
    double? startLng,
    String? startLabel,
    DateTime? startDate,
    int? days,
    Pace? pace,
    Set<PlaceCategory>? interests,
    BudgetBand? budget,
    VehicleType? vehicle,
  }) =>
      PlanForm(
        region: region ?? this.region,
        startLat: startLat ?? this.startLat,
        startLng: startLng ?? this.startLng,
        startLabel: startLabel ?? this.startLabel,
        startDate: startDate ?? this.startDate,
        days: days ?? this.days,
        pace: pace ?? this.pace,
        interests: interests ?? this.interests,
        budget: budget ?? this.budget,
        vehicle: vehicle ?? this.vehicle,
      );

  TripRequest toRequest() => TripRequest(
        regionSlug: region!.slug,
        startLat: startLat,
        startLng: startLng,
        startLabel: startLabel,
        startDate: startDate,
        days: days,
        pace: pace,
        interests: interests,
        budget: budget,
        vehicle: vehicle,
      );
}

/// Kept alive so Explore can preselect a region before /plan opens.
final planFormProvider = NotifierProvider<PlanFormController, PlanForm>(PlanFormController.new);

class PlanFormController extends Notifier<PlanForm> {
  @override
  PlanForm build() {
    final prefs = ref.watch(userPreferencesProvider);
    return PlanForm(
      startDate: DateTime.now().add(const Duration(days: 7)),
      pace: prefs.pace,
      interests: prefs.effectiveInterests,
      budget: prefs.budget,
      vehicle: prefs.vehicle,
    );
  }

  void update(PlanForm Function(PlanForm) f) => state = f(state);

  /// False when permission is refused or GPS gives no fix.
  Future<bool> useCurrentLocation() async {
    final here = await currentPosition();
    if (here == null) return false;
    update((f) => f.copyWith(startLat: here.latitude, startLng: here.longitude, startLabel: AppStrings.myLocation));
    return true;
  }

  void toggleInterest(PlaceCategory c) {
    final s = {...state.interests};
    s.contains(c) ? s.remove(c) : s.add(c);
    state = state.copyWith(interests: s);
  }

  /// POST /trips: the server planner builds the itinerary. Throws ApiException on failure.
  Future<Trip> submit() async {
    final trip = await ref.read(tripsRepositoryProvider).create(state.toRequest());
    ref.invalidate(myTripsProvider);
    return trip;
  }
}
