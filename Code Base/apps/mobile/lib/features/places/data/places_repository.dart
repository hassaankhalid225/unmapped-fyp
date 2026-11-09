import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../../core/dummy/dummy_data.dart';
import '../../../core/storage/local_cache.dart';
import '../../../shared/models/json.dart';
import '../../../shared/models/place.dart';

final placesRepositoryProvider = Provider<PlacesRepository>(
  (ref) => PlacesRepository(ref.watch(dummyDataProvider), ref.watch(localCacheProvider)),
);

/// Places from local dummy data. Every call is immediate, so screens need no loader.
class PlacesRepository {
  PlacesRepository(this._data, this._cache);
  final DummyData _data;
  final LocalCache _cache;

  PlaceDetail detail(String id) => PlaceDetail.fromJson(_data.place(id));

  List<PlaceSummary> search({String? q, String? regionId, bool? hidden, required int limit}) {
    final term = q?.toLowerCase() ?? '';
    return _data.places
        .where(
          (Json p) =>
              p.str('name').toLowerCase().contains(term) &&
              (regionId == null || p.str('region_id') == regionId) &&
              (hidden == null || p.boolean('is_hidden') == hidden),
        )
        .take(limit)
        .map(PlaceSummary.fromJson)
        .toList();
  }

  /// Clears anything left in the queue from earlier builds; returns how many.
  int flushQueue() {
    final jobs = _cache.pendingJobs.keys.toList();
    jobs.forEach(_cache.dequeue);
    return jobs.length;
  }
}
