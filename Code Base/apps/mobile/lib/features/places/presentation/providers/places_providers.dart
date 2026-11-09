import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../../../core/constants/app_constants.dart';
import '../../../../shared/models/place.dart';
import '../../data/places_repository.dart';

final placeDetailProvider =
    Provider.autoDispose.family<PlaceDetail, String>((ref, id) => ref.watch(placesRepositoryProvider).detail(id));

/// Short list of hidden spots for the Explore screen.
final hiddenPlacesProvider = Provider.autoDispose<List<PlaceSummary>>(
  (ref) => ref.watch(placesRepositoryProvider).search(hidden: true, limit: AppConstants.hiddenPreviewLimit),
);
