import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../../../shared/models/region.dart';
import '../../../auth/presentation/providers/auth_controller.dart';
import '../../../places/presentation/providers/places_providers.dart';
import '../../data/experiences_repository.dart';

/// Regions to label experiences with. A failure only drops the location label.
Future<List<Region>> _regions(Ref ref) async {
  try {
    return await ref.watch(regionsProvider.future);
  } on Object {
    return const [];
  }
}

/// Every experience (GET /experiences), region names filled in.
final experiencesProvider = FutureProvider.autoDispose<List<ExperienceItem>>((ref) async {
  final regions = await _regions(ref);
  return ref.watch(experiencesRepositoryProvider).list(regions);
});

/// Featured packages for the Home carousel.
final featuredExperiencesProvider = FutureProvider.autoDispose<List<ExperienceItem>>((ref) async {
  final all = await ref.watch(experiencesProvider.future);
  final featured = all.where((e) => e.isRecommended).toList();
  return featured.isEmpty ? all : featured;
});

final experienceProvider = FutureProvider.autoDispose.family<ExperienceItem, String>((ref, id) async {
  final regions = await _regions(ref);
  return ref.watch(experiencesRepositoryProvider).get(id, regions);
});

/// Experience wishlist (on this phone only — no backend endpoint yet). Resets with the account.
final savedExperiencesProvider =
    NotifierProvider<SavedExperiencesController, Set<String>>(SavedExperiencesController.new);

class SavedExperiencesController extends Notifier<Set<String>> {
  @override
  Set<String> build() {
    ref.watch(currentUserIdProvider);
    return ref.read(experiencesRepositoryProvider).savedIds;
  }

  /// Returns true when the experience is now saved.
  bool toggle(String id) {
    final next = {...state};
    final nowSaved = !next.remove(id);
    if (nowSaved) next.add(id);
    state = next;
    ref.read(experiencesRepositoryProvider).saveIds(next);
    return nowSaved;
  }
}
