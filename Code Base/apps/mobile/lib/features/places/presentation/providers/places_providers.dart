import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../../../core/constants/app_constants.dart';
import '../../../../core/storage/local_cache.dart';
import '../../../../core/utils/location.dart';
import '../../../../shared/models/place.dart';
import '../../../../shared/models/region.dart';
import '../../../auth/presentation/providers/auth_controller.dart';
import '../../data/places_repository.dart';

/// Active regions (GET /regions). Kept alive: many screens need them.
final regionsProvider = FutureProvider<List<Region>>((ref) => ref.watch(placesRepositoryProvider).regions());

/// Filters for GET /places. Records compare by value, so each distinct query is cached once.
typedef PlaceQuery = ({String? q, String? regionId, bool? hidden, int limit});

final placeSearchProvider = FutureProvider.autoDispose.family<List<PlaceSummary>, PlaceQuery>(
  (ref, q) => ref.watch(placesRepositoryProvider).search(q: q.q, regionId: q.regionId, hidden: q.hidden, limit: q.limit),
);

final placeDetailProvider =
    FutureProvider.autoDispose.family<PlaceDetail, String>((ref, id) => ref.watch(placesRepositoryProvider).detail(id));

/// Short list of hidden spots for the Home screen.
final hiddenPlacesProvider = FutureProvider.autoDispose<List<PlaceSummary>>(
  (ref) => ref.watch(placesRepositoryProvider).search(hidden: true, limit: AppConstants.hiddenPreviewLimit),
);

/// Other places within a few km (GET /places/nearby).
final nearbyPlacesProvider = FutureProvider.autoDispose.family<List<PlaceSummary>, (double, double)>(
  (ref, at) => ref.watch(placesRepositoryProvider).nearby(at.$1, at.$2, radiusM: AppConstants.nearbyRadiusMeters),
);

final placeReviewsProvider = FutureProvider.autoDispose.family<List<PlaceReview>, String>(
  (ref, id) => ref.watch(placesRepositoryProvider).reviews(id),
);

/// Explorer passport (check-ins) of the signed-in traveller.
final passportProvider = FutureProvider.autoDispose<Passport>((ref) {
  ref.watch(currentUserIdProvider);
  return ref.watch(placesRepositoryProvider).passport();
});

final mySubmissionsProvider = FutureProvider.autoDispose<List<SpotSubmission>>((ref) {
  ref.watch(currentUserIdProvider);
  return ref.watch(placesRepositoryProvider).mySubmissions();
});

/// Saved places (wishlist) with optimistic toggling.
final wishlistProvider = AsyncNotifierProvider<WishlistController, List<PlaceSummary>>(WishlistController.new);

/// Ids in the wishlist, for heart icons. Empty while loading.
final savedPlaceIdsProvider = Provider<Set<String>>(
  (ref) => {for (final p in ref.watch(wishlistProvider).valueOrNull ?? const <PlaceSummary>[]) p.id},
);

class WishlistController extends AsyncNotifier<List<PlaceSummary>> {
  PlacesRepository get _repo => ref.read(placesRepositoryProvider);

  @override
  Future<List<PlaceSummary>> build() {
    if (ref.watch(currentUserIdProvider) == null) return Future.value(const []);
    return _repo.savedPlaces();
  }

  /// Saves or removes [place]. Returns true when it is now saved. Rolls back and rethrows on failure.
  Future<bool> toggle(PlaceSummary place) async {
    final before = state.valueOrNull ?? const <PlaceSummary>[];
    final saved = before.any((p) => p.id == place.id);
    state = AsyncData(saved ? before.where((p) => p.id != place.id).toList() : [place, ...before]);
    try {
      saved ? await _repo.unsavePlace(place.id) : await _repo.savePlace(place.id);
      return !saved;
    } catch (_) {
      state = AsyncData(before);
      rethrow;
    }
  }
}

/// Number of check-ins/reviews waiting in the offline queue. Updates live.
final pendingSyncCountProvider = Provider<int>((ref) {
  final cache = ref.watch(localCacheProvider);
  final changes = cache.queueChanges;
  void listener() => ref.invalidateSelf();
  changes.addListener(listener);
  ref.onDispose(() => changes.removeListener(listener));
  return cache.pendingJobs.length;
});

/// Check-in at a place using the phone's position. Null when there is no location fix.
final checkInProvider = Provider<Future<WriteResult?> Function(String placeId)>((ref) {
  return (placeId) async {
    final here = await currentPosition();
    if (here == null) return null;
    final result = await ref.read(placesRepositoryProvider).checkIn(placeId, lat: here.latitude, lng: here.longitude);
    ref.invalidate(passportProvider);
    return result;
  };
});
