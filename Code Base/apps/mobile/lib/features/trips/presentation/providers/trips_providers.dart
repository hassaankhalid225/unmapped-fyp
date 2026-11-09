import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:geolocator/geolocator.dart';

import '../../../../core/constants/app_constants.dart';
import '../../../../core/constants/app_enums.dart';
import '../../../../core/constants/app_strings.dart';
import '../../../account/data/user_data.dart';
import '../../data/trip_models.dart';
import '../../data/trips_repository.dart';

final regionsProvider = Provider<List<Region>>((ref) => ref.watch(tripsRepositoryProvider).regions());

final myTripsProvider = Provider.autoDispose<List<TripListItem>>((ref) => ref.watch(tripsRepositoryProvider).list());

/// One trip + its actions (re-route, download). Keyed by trip id.
final tripControllerProvider =
    NotifierProvider.autoDispose.family<TripController, Trip, String>(TripController.new);

class TripController extends AutoDisposeFamilyNotifier<Trip, String> {
  TripsRepository get _repo => ref.read(tripsRepositoryProvider);

  @override
  Trip build(String arg) => _repo.get(arg);

  void reroute(RerouteRequest req) => state = _repo.reroute(arg, req);

  List<TripVersion> versions() => _repo.versions(arg);

  void restore(int version) => state = _repo.restore(arg, version);

  void rename(String title) {
    state = _repo.rename(arg, title);
    ref.invalidate(myTripsProvider);
  }

  void deleteTrip() => _repo.delete(arg);

  void downloadOffline() => _repo.downloadOffline(arg);
  bool get isOffline => _repo.isOffline(arg);
}

/// Locked place ids per trip (UI state for the re-route sheet).
final lockedPlacesProvider = StateProvider.autoDispose.family<Set<String>, String>((_, __) => <String>{});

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
    final prefs = ref.read(userDataProvider);
    return PlanForm(
      startDate: DateTime.now().add(const Duration(days: 7)),
      pace: prefs.pace,
      interests: prefs.interests,
      budget: prefs.budget,
      vehicle: prefs.vehicle,
    );
  }

  void update(PlanForm Function(PlanForm) f) => state = f(state);

  /// False when permission is refused or GPS gives no fix.
  Future<bool> useCurrentLocation() async {
    try {
      var perm = await Geolocator.checkPermission();
      if (perm == LocationPermission.denied) perm = await Geolocator.requestPermission();
      if (perm == LocationPermission.denied || perm == LocationPermission.deniedForever) return false;
      final pos = await Geolocator.getCurrentPosition();
      update((f) => f.copyWith(startLat: pos.latitude, startLng: pos.longitude, startLabel: AppStrings.myLocation));
      return true;
    } on Exception {
      return false;
    }
  }

  void toggleInterest(PlaceCategory c) {
    final s = {...state.interests};
    s.contains(c) ? s.remove(c) : s.add(c);
    state = state.copyWith(interests: s);
  }

  Trip submit() {
    final trip = ref.read(tripsRepositoryProvider).create(state.toRequest());
    ref.invalidate(myTripsProvider);
    return trip;
  }
}
