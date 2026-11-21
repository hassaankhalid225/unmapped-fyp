import 'package:flutter/foundation.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:google_sign_in/google_sign_in.dart';

import '../../../core/config/env.dart';
import '../../../core/constants/api_endpoints.dart';
import '../../../core/constants/app_strings.dart';
import '../../../core/constants/storage_keys.dart';
import '../../../core/network/api_client.dart';
import '../../../core/network/api_exception.dart';
import '../../../core/network/offline_first.dart';
import '../../../core/storage/local_cache.dart';
import '../../../core/storage/secure_store.dart';
import '../../../core/utils/logger.dart';
import '../../../shared/models/json.dart';
import '../../../shared/models/user.dart';

export '../../../shared/models/user.dart';

final googleSignInProvider = Provider<GoogleSignIn>(
  (_) => GoogleSignIn(
    clientId: Env.googleIosClientId.isEmpty ? null : Env.googleIosClientId,
    serverClientId: Env.googleWebClientId.isEmpty ? null : Env.googleWebClientId,
  ),
);

final authRepositoryProvider = Provider<AuthRepository>(
  (ref) => AuthRepository(
    ref.watch(apiClientProvider),
    ref.watch(secureStoreProvider),
    ref.watch(localCacheProvider),
    ref.watch(googleSignInProvider),
  ),
);

/// Result of POST /auth/forgot-password. [devToken] is only set by a local backend without SMTP.
typedef ForgotPasswordResult = ({String message, String? devToken});

/// Email/password and Google sign-in against /auth, the profile at /users/me.
/// Tokens live in secure storage; the last profile is cached so the app opens offline.
class AuthRepository {
  AuthRepository(this._api, this._tokens, this._cache, this._google);
  final ApiClient _api;
  final SecureStore _tokens;
  final LocalCache _cache;
  final GoogleSignIn _google;

  OfflineFirst get _offline => OfflineFirst(_cache);

  Future<void> _saveTokens(Json pair) =>
      _tokens.saveTokens(access: pair.str('access_token'), refresh: pair.str('refresh_token'));

  Future<AppUser> _signedIn(Json pair) async {
    await _saveTokens(pair);
    return me();
  }

  Future<bool> get hasSession async => await _tokens.accessToken != null || await _tokens.refreshToken != null;

  /// GET /users/me, falling back to the cached profile when offline.
  Future<AppUser> me() => _offline.fetch(
        key: StorageKeys.cacheMe,
        remote: () => _api.get<Json>(ApiEndpoints.me),
        parse: (j) => AppUser.fromJson(j! as Json),
      );

  /// The signed-in user to resume with, or null when there is no (valid) session.
  Future<AppUser?> restore() async {
    if (!await hasSession) return null;
    try {
      return await me();
    } on ApiException catch (e) {
      if (e.isUnauthorized) {
        await _tokens.clear();
        return null;
      }
      rethrow;
    }
  }

  Future<AppUser> login(String email, String password) async =>
      _signedIn(await _api.post<Json>(ApiEndpoints.login, body: {'email': email, 'password': password}));

  Future<AppUser> register(String name, String email, String password) async => _signedIn(
        await _api.post<Json>(ApiEndpoints.register, body: {'full_name': name, 'email': email, 'password': password}),
      );

  /// Opens the Google account picker and trades its ID token for our tokens.
  /// Null when the person closes the picker.
  Future<AppUser?> continueWithGoogle() async {
    // On iOS the Google SDK aborts the app without a client id, so stop here instead.
    if (defaultTargetPlatform == TargetPlatform.iOS && Env.googleIosClientId.isEmpty) {
      throw const ApiException(AppStrings.googleFailed, code: 'google_not_configured');
    }
    final account = await _google.signIn();
    if (account == null) return null;
    final idToken = (await account.authentication).idToken;
    if (idToken == null) throw const ApiException(AppStrings.googleFailed, code: 'google_no_id_token');
    return _signedIn(await _api.post<Json>(ApiEndpoints.google, body: {'id_token': idToken}));
  }

  Future<ForgotPasswordResult> forgotPassword(String email) async {
    final res = await _api.post<Json>(ApiEndpoints.forgotPassword, body: {'email': email});
    return (message: res.strOrNull('message') ?? AppStrings.forgotSentFallback, devToken: res.strOrNull('dev_token'));
  }

  Future<void> resetPassword(String token, String newPassword) =>
      _api.post<dynamic>(ApiEndpoints.resetPassword, body: {'token': token, 'new_password': newPassword});

  Future<AppUser> _storeMe(Json j) async {
    await _cache.writeJson(StorageKeys.cacheMe, j);
    return AppUser.fromJson(j);
  }

  Future<AppUser> updateProfile({String? fullName, String? homeCity}) async => _storeMe(
        await _api.patch<Json>(ApiEndpoints.me, body: {
          if (fullName != null) 'full_name': fullName,
          if (homeCity != null) 'home_city': homeCity,
        }),
      );

  Future<AppUser> setPreferences(UserPreferences prefs) async =>
      _storeMe(await _api.put<Json>(ApiEndpoints.myPreferences, body: prefs.toJson()));

  Future<void> deleteAccount() async {
    await _api.delete(ApiEndpoints.me);
    await _forget();
  }

  /// Revokes the refresh token when online; always forgets everything on this phone.
  Future<void> logout() async {
    final refresh = await _tokens.refreshToken;
    if (refresh != null) {
      try {
        await _api.post<dynamic>(ApiEndpoints.logout, body: {'refresh_token': refresh});
      } on ApiException catch (e) {
        AppLogger.d('logout: ${e.message}');
      }
    }
    await _forget();
  }

  /// Local sign-out only (used when the server already rejected the session).
  Future<void> _forget() async {
    await _tokens.clear();
    await _cache.clearAccountData();
    try {
      await _google.signOut();
    } on Object catch (e) {
      // Not signed in with Google, or no platform plugin: nothing to undo.
      AppLogger.d('google sign-out: $e');
    }
  }

  Future<void> forgetLocally() => _forget();
}
