import 'dart:convert';

import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:hive_ce_flutter/hive_ce_flutter.dart';

import '../constants/app_constants.dart';
import '../constants/storage_keys.dart';

final localCacheProvider = Provider<LocalCache>((_) => LocalCache());

/// Hive-backed key/value store for settings, offline trips and the sync queue.
/// Values are stored as JSON strings so no TypeAdapters/codegen are needed.
class LocalCache {
  static Future<void> init() async {
    await Hive.initFlutter();
    await Future.wait([
      Hive.openBox<String>(StorageKeys.settingsBox),
      Hive.openBox<String>(StorageKeys.offlineTripsBox),
      Hive.openBox<String>(StorageKeys.syncQueueBox),
    ]);
  }

  Box<String> get _settings => Hive.box<String>(StorageKeys.settingsBox);
  Box<String> get _trips => Hive.box<String>(StorageKeys.offlineTripsBox);
  Box<String> get _queue => Hive.box<String>(StorageKeys.syncQueueBox);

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

  // offline trips
  Future<void> saveTrip(String id, Map<String, dynamic> bundle) => _trips.put(id, jsonEncode(bundle));
  Map<String, dynamic>? readTrip(String id) {
    final raw = _trips.get(id);
    return raw == null ? null : jsonDecode(raw) as Map<String, dynamic>;
  }

  bool hasTrip(String id) => _trips.containsKey(id);
  List<String> get offlineTripIds => _trips.keys.cast<String>().toList();
  Future<void> deleteTrip(String id) => _trips.delete(id);

  // the traveller's saved places, reviews and settings
  Map<String, dynamic> get userData {
    final raw = _settings.get(StorageKeys.userData);
    return raw == null ? {} : jsonDecode(raw) as Map<String, dynamic>;
  }

  Future<void> saveUserData(Map<String, dynamic> data) => _settings.put(StorageKeys.userData, jsonEncode(data));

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

  // dummy session and trips, used while the app is not attached to the API
  Map<String, dynamic>? get dummyUser {
    final raw = _settings.get(StorageKeys.dummyUser);
    return raw == null ? null : jsonDecode(raw) as Map<String, dynamic>;
  }

  Future<void> saveDummyUser(Map<String, dynamic> user) => _settings.put(StorageKeys.dummyUser, jsonEncode(user));
  Future<void> clearDummyUser() => _settings.delete(StorageKeys.dummyUser);

  Map<String, List<Map<String, dynamic>>>? get dummyTrips {
    final raw = _settings.get(StorageKeys.dummyTrips);
    if (raw == null) return null;
    return (jsonDecode(raw) as Map<String, dynamic>).map(
      (id, versions) => MapEntry(id, (versions as List<dynamic>).cast<Map<String, dynamic>>().toList()),
    );
  }

  Future<void> saveDummyTrips(Map<String, List<Map<String, dynamic>>> trips) =>
      _settings.put(StorageKeys.dummyTrips, jsonEncode(trips));

  // sync queue (offline check-ins etc.)
  Future<void> enqueue(String key, Map<String, dynamic> job) => _queue.put(key, jsonEncode(job));
  Map<String, Map<String, dynamic>> get pendingJobs => {
        for (final k in _queue.keys.cast<String>()) k: jsonDecode(_queue.get(k)!) as Map<String, dynamic>,
      };
  Future<void> dequeue(String key) => _queue.delete(key);
}
