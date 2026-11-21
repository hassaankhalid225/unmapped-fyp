import '../storage/local_cache.dart';
import 'api_exception.dart';

/// Network first, last good response second.
///
/// Every successful read is written to the Hive `api_cache` box under [key]. When the network
/// is unavailable (or the server is down) the cached copy is returned instead, so screens keep
/// showing what the traveller saw last time. With nothing cached the original error is rethrown.
class OfflineFirst {
  const OfflineFirst(this._cache);
  final LocalCache _cache;

  Future<T> fetch<T>({
    required String key,
    required Future<Object?> Function() remote,
    required T Function(Object? json) parse,
  }) async {
    try {
      final json = await remote();
      final parsed = parse(json);
      await _cache.writeJson(key, json);
      return parsed;
    } on ApiException catch (e) {
      if (!e.canUseCache) rethrow;
      final cached = _cache.readJson(key);
      if (cached == null) rethrow;
      return parse(cached);
    }
  }

  /// The cached copy only (no network). Null when nothing was saved yet.
  T? cached<T>(String key, T Function(Object? json) parse) {
    final json = _cache.readJson(key);
    return json == null ? null : parse(json);
  }
}
