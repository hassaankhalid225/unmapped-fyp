import 'package:flutter/foundation.dart';
import 'package:flutter/services.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:google_sign_in/google_sign_in.dart';

import '../../../core/config/env.dart';
import '../../../core/constants/app_strings.dart';
import '../../../core/constants/dummy_constants.dart';
import '../../../core/storage/local_cache.dart';
import '../../../shared/models/json.dart';

class AppUser {
  const AppUser({required this.id, required this.email, required this.fullName, required this.role, this.avatarUrl});
  final String id, email, fullName, role;
  final String? avatarUrl;

  factory AppUser.fromJson(Json j) => AppUser(
        id: j.str('id'),
        email: j.str('email'),
        fullName: j.str('full_name'),
        role: j.str('role'),
        avatarUrl: j.strOrNull('avatar_url'),
      );
}

final authRepositoryProvider = Provider<AuthRepository>((ref) => AuthRepository(ref.watch(localCacheProvider)));

/// Email and guest sign-in are dummy and live on this phone.
/// Google sign-in is the real Google account picker.
class AuthRepository {
  AuthRepository(this._cache);
  final LocalCache _cache;

  late final _google = GoogleSignIn(
    clientId: Env.googleIosClientId.isEmpty ? null : Env.googleIosClientId,
    serverClientId: Env.googleWebClientId.isEmpty ? null : Env.googleWebClientId,
  );

  static const _notSetUp = 'google-not-configured';

  AppUser _signIn(String name, String email, {String? avatar}) {
    final user = <String, dynamic>{
      'id': email,
      'email': email,
      'full_name': name,
      'role': DummyConstants.userRole,
      'avatar_url': avatar,
    };
    _cache.saveDummyUser(user);
    return AppUser.fromJson(user);
  }

  AppUser? get currentUser {
    final saved = _cache.dummyUser;
    return saved == null ? null : AppUser.fromJson(saved);
  }

  AppUser login(String email) {
    final handle = email.split('@').first;
    return _signIn(handle[0].toUpperCase() + handle.substring(1), email);
  }

  AppUser register(String name, String email) => _signIn(name, email);

  AppUser continueAsGuest() => _signIn(AppStrings.guestName, AppStrings.guestEmail);

  /// Null when the person closes the account picker.
  Future<AppUser?> continueWithGoogle() async {
    // On iOS the Google SDK aborts the app without a client id, so stop here instead.
    if (defaultTargetPlatform == TargetPlatform.iOS && Env.googleIosClientId.isEmpty) {
      throw PlatformException(code: _notSetUp);
    }
    final account = await _google.signIn();
    if (account == null) return null;
    return _signIn(account.displayName ?? account.email, account.email, avatar: account.photoUrl);
  }

  AppUser rename(AppUser user, String name) => _signIn(name, user.email, avatar: user.avatarUrl);

  void logout() {
    _cache.clearDummyUser();
    _google.signOut().catchError((Object e) {
      debugPrint('google sign-out: $e');
      return null;
    });
  }
}
