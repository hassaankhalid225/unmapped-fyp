import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../../../core/theme/app_motion.dart';
import '../../data/auth_repository.dart';

enum AuthStatus { unknown, authenticated, unauthenticated }

class AuthState {
  const AuthState(this.status, {this.user});
  final AuthStatus status;
  final AppUser? user;
}

final authControllerProvider = NotifierProvider<AuthController, AuthState>(AuthController.new);

class AuthController extends Notifier<AuthState> {
  AuthRepository get _repo => ref.read(authRepositoryProvider);

  @override
  AuthState build() {
    Future<void>.delayed(AppMotion.splashHold, _restore);
    return const AuthState(AuthStatus.unknown);
  }

  void _restore() {
    final user = _repo.currentUser;
    state = user == null ? const AuthState(AuthStatus.unauthenticated) : AuthState(AuthStatus.authenticated, user: user);
  }

  void _enter(AppUser user) => state = AuthState(AuthStatus.authenticated, user: user);

  void login(String email) => _enter(_repo.login(email));

  void register(String name, String email) => _enter(_repo.register(name, email));

  void continueAsGuest() => _enter(_repo.continueAsGuest());

  /// Throws PlatformException when Google sign-in is not set up.
  Future<void> continueWithGoogle() async {
    final user = await _repo.continueWithGoogle();
    if (user != null) _enter(user);
  }

  void rename(String name) {
    final user = state.user;
    if (user != null) _enter(_repo.rename(user, name));
  }

  void deleteAccount() => logout();

  void logout() {
    _repo.logout();
    state = const AuthState(AuthStatus.unauthenticated);
  }
}
