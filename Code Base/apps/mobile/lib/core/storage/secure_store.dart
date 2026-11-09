import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_secure_storage/flutter_secure_storage.dart';

import '../constants/storage_keys.dart';

final secureStoreProvider = Provider<SecureStore>((_) => SecureStore(const FlutterSecureStorage()));

/// Tokens only. Everything else goes to Hive (LocalCache).
class SecureStore {
  SecureStore(this._s);
  final FlutterSecureStorage _s;

  Future<String?> get accessToken => _s.read(key: StorageKeys.accessToken);
  Future<String?> get refreshToken => _s.read(key: StorageKeys.refreshToken);

  Future<void> saveTokens({required String access, required String refresh}) async {
    await _s.write(key: StorageKeys.accessToken, value: access);
    await _s.write(key: StorageKeys.refreshToken, value: refresh);
  }

  Future<void> clear() async {
    await _s.delete(key: StorageKeys.accessToken);
    await _s.delete(key: StorageKeys.refreshToken);
  }
}
