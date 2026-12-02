import 'dart:convert';

import 'package:flutter/foundation.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:hive_ce_flutter/hive_ce_flutter.dart';

import '../constants/app_constants.dart';
import '../constants/storage_keys.dart';

final localCacheProvider = Provider<LocalCache>((_) => LocalCache());

/// Hive-backed key/value store for settings, the API response cache, offline trips and the sync queue.
/// Values are stored as JSON strings so no TypeAdapters/codegen are needed.
class LocalCache {
  static const _schema = '2';

  static const _boxes = [
    StorageKeys.settingsBox,
    StorageKeys.offlineTripsBox,
    StorageKeys.syncQueueBox,
    StorageKeys.apiCacheBox,
  ];

  /// Opens every box. Pass [path] in tests (no path_provider there).
  static Future<void> init({String? path}) async {
    path == null ? await Hive.initFlutter() : Hive.init(path);
    await Future.wait(_boxes.map(Hive.openBox<String>));
    await LocalCache().migrate();
  }

  Box<String> get _settings => Hive.box<String>(StorageKeys.settingsBox);
  Box<String> get _trips => Hive.box<String>(StorageKeys.offlineTripsBox);
  Box<String> get _queue => Hive.box<String>(StorageKeys.syncQueueBox);
  Box<String> get _api => Hive.box<String>(StorageKeys.apiCacheBox);

  /// Removes everything the old local-only builds wrote (dummy session, dummy trips,
  /// phone-only wishlist/reviews). Device toggles from the old `user_data` blob are kept.
  Future<void> migrate() async {
    if (_settings.get(StorageKeys.schemaVersion) == _schema) return;
    final legacy = _settings.get(StorageKeys.legacyUserData);
    if (legacy != null) {
      final old = jsonDecode(legacy) as Map<String, dynamic>;
      final keep = {
        for (final k in DeviceSettingsKeys.all)
          if (old[k] is bool) k: old[k],
      };
      if (keep.isNotEmpty) await saveDeviceSettings({...deviceSettings, ...keep});
    }
    for (final k in StorageKeys.legacyKeys) {
      await _settings.delete(k);
    }
    // Old offline copies were bare trip JSON from the on-phone builder; real bundles have a "trip" key.
    for (final id in _trips.keys.cast<String>().toList()) {
      final raw = _trips.get(id);
      if (raw == null || !(jsonDecode(raw) as Map<String, dynamic>).containsKey('trip')) await _trips.delete(id);
    }
    await _queue.clear();
    await _settings.put(StorageKeys.schemaVersion, _schema);
  }

  // settings
  bool get onboardingDone => _settings.get(StorageKeys.onboardingDone) == 'true';
  Future<void> setOnboardingDone() => _settings.put(StorageKeys.onboardingDone, 'true');

  // recent searches
  List<String> get recentSearches {
    final raw = _settings.get(StorageKeys.recentSearches);
    return raw == null ? const [] : (jsonDecode(raw) as List<dynamic>).cast<String>();
  }

  Future<void> addRecentSearch(String q) => _settings.put(
        StorageKeys.recentSearches,
        jsonEncode([q, ...recentSearches.where((e) => e != q)].take(AppConstants.recentSearchLimit).toList()),
      );
  Future<void> clearRecentSearches() => _settings.delete(StorageKeys.recentSearches);

  // device-only settings (notification toggles, language, data saving)
  Map<String, dynamic> get deviceSettings {
    final raw = _settings.get(StorageKeys.deviceSettings);
    return raw == null ? {} : jsonDecode(raw) as Map<String, dynamic>;
  }

  Future<void> saveDeviceSettings(Map<String, dynamic> data) =>
      _settings.put(StorageKeys.deviceSettings, jsonEncode(data));

  // experiences wishlist (the API has no endpoint for it yet, so it stays on this phone)
  Set<String> get savedExperiences {
    final raw = _settings.get(StorageKeys.savedExperiences);
    return raw == null ? <String>{} : (jsonDecode(raw) as List<dynamic>).cast<String>().toSet();
  }

  Future<void> saveSavedExperiences(Set<String> ids) =>
      _settings.put(StorageKeys.savedExperiences, jsonEncode(ids.toList()));

  // packing list ticks per trip (device only; survives offline)
  Set<String> packingChecked(String tripId) {
    final raw = _settings.get(StorageKeys.packingChecked(tripId));
    return raw == null ? <String>{} : (jsonDecode(raw) as List<dynamic>).cast<String>().toSet();
  }

  Future<void> savePackingChecked(String tripId, Set<String> keys) =>
      _settings.put(StorageKeys.packingChecked(tripId), jsonEncode(keys.toList()));

  // API response cache
  Object? readJson(String key) {
    final raw = _api.get(key);
    return raw == null ? null : jsonDecode(raw);
  }

  Future<void> writeJson(String key, Object? value) => _api.put(key, jsonEncode(value));
  Future<void> removeJson(String key) => _api.delete(key);

  // offline trips (full bundle from GET /trips/{id}/offline-bundle)
  Future<void> saveTrip(String id, Map<String, dynamic> bundle) => _trips.put(id, jsonEncode(bundle));
  Map<String, dynamic>? readTrip(String id) {
    final raw = _trips.get(id);
    return raw == null ? null : jsonDecode(raw) as Map<String, dynamic>;
  }

  bool hasTrip(String id) => _trips.containsKey(id);
  List<String> get offlineTripIds => _trips.keys.cast<String>().toList();
  Future<void> deleteTrip(String id) => _trips.delete(id);

  /// Fires whenever a trip is downloaded or removed.
  ValueListenable<Box<String>> get offlineTripChanges => _trips.listenable();

  // road geometry from Google, reused until it expires
  String? readRoute(String key, Duration life) {
    final raw = _settings.get('${StorageKeys.routePrefix}$key');
    if (raw == null) return null;
    final saved = jsonDecode(raw) as Map<String, dynamic>;
    final age = DateTime.now().difference(DateTime.parse(saved['at'] as String));
    return age > life ? null : saved['polyline'] as String;
  }

  Future<void> saveRoute(String key, String polyline) => _settings.put(
        '${StorageKeys.routePrefix}$key',
        jsonEncode({'at': DateTime.now().toIso8601String(), 'polyline': polyline}),
      );

  // sync queue (check-ins and reviews made offline)
  Future<void> enqueue(String key, Map<String, dynamic> job) => _queue.put(key, jsonEncode(job));
  Map<String, Map<String, dynamic>> get pendingJobs => {
        for (final k in _queue.keys.cast<String>()) k: jsonDecode(_queue.get(k)!) as Map<String, dynamic>,
      };
  Future<void> dequeue(String key) => _queue.delete(key);

  /// Fires whenever the queue changes, so badges can update.
  ValueListenable<Box<String>> get queueChanges => _queue.listenable();

  /// Everything tied to the signed-in account. Device settings and onboarding survive.
  Future<void> clearAccountData() async {
    await _api.clear();
    await _trips.clear();
    await _queue.clear();
    await _settings.delete(StorageKeys.savedExperiences);
    final packing = StorageKeys.packingChecked('');
    for (final k in _settings.keys.cast<String>().where((k) => k.startsWith(packing)).toList()) {
      await _settings.delete(k);
    }
  }
}
