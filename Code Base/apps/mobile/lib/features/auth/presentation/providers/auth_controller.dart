import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../../../core/network/api_exception.dart';
import '../../../../core/network/dio_client.dart';
import '../../../../core/theme/app_motion.dart';
import '../../../../core/utils/logger.dart';
import '../../data/auth_repository.dart';

enum AuthStatus { unknown, authenticated, unauthenticated }

class AuthState {
  const AuthState(this.status, {this.user});
  final AuthStatus status;
  final AppUser? user;
}

final authControllerProvider = NotifierProvider<AuthController, AuthState>(AuthController.new);

/// Id of the signed-in traveller. Account-scoped providers watch this so they reset on logout/login.
final currentUserIdProvider = Provider<String?>((ref) => ref.watch(authControllerProvider.select((s) => s.user?.id)));

/// The signed-in traveller's travel defaults (pre-fill the plan form).
final userPreferencesProvider = Provider<UserPreferences>(
  (ref) => ref.watch(authControllerProvider.select((s) => s.user?.preferences)) ?? const UserPreferences(),
);

/// Session state. Every method that talks to the API throws [ApiException] on failure,
/// so screens can show the server's message.
class AuthController extends Notifier<AuthState> {
  AuthRepository get _repo => ref.read(authRepositoryProvider);

  @override
  AuthState build() {
    // The refresh token was rejected → back to login.
    ref.listen(sessionExpiredProvider, (_, __) => _expire());
    Future<void>.delayed(AppMotion.splashHold, _restore);
    return const AuthState(AuthStatus.unknown);
  }

  Future<void> _restore() async {
    try {
      final user = await _repo.restore();
      state = user == null ? const AuthState(AuthStatus.unauthenticated) : AuthState(AuthStatus.authenticated, user: user);
    } on ApiException catch (e) {
      // Tokens exist but the profile could not be loaded and nothing is cached: ask to sign in again.
      AppLogger.d('restore failed: ${e.message}');
      state = const AuthState(AuthStatus.unauthenticated);
    }
  }

  Future<void> _expire() async {
    await _repo.forgetLocally();
    state = const AuthState(AuthStatus.unauthenticated);
  }

  void _enter(AppUser user) => state = AuthState(AuthStatus.authenticated, user: user);

  Future<void> login(String email, String password) async => _enter(await _repo.login(email, password));

  Future<void> register(String name, String email, String password) async =>
      _enter(await _repo.register(name, email, password));

  Future<void> continueWithGoogle() async {
    final user = await _repo.continueWithGoogle();
    if (user != null) _enter(user);
  }

  Future<ForgotPasswordResult> forgotPassword(String email) => _repo.forgotPassword(email);

  Future<void> resetPassword(String token, String newPassword) => _repo.resetPassword(token, newPassword);

  Future<void> updateProfile({String? fullName, String? homeCity}) async =>
      _enter(await _repo.updateProfile(fullName: fullName, homeCity: homeCity));

  Future<void> setPreferences(UserPreferences prefs) async => _enter(await _repo.setPreferences(prefs));

  /// Re-reads the profile (pull to refresh).
  Future<void> refreshProfile() async => _enter(await _repo.me());

  Future<void> deleteAccount() async {
    await _repo.deleteAccount();
    state = const AuthState(AuthStatus.unauthenticated);
  }

  Future<void> logout() async {
    await _repo.logout();
    state = const AuthState(AuthStatus.unauthenticated);
  }
}
