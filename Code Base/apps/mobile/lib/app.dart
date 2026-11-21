import 'dart:async';

import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import 'core/constants/app_constants.dart';
import 'core/router/app_router.dart';
import 'core/theme/app_overlay.dart';
import 'core/theme/app_theme.dart';
import 'core/utils/logger.dart';
import 'features/auth/presentation/providers/auth_controller.dart';
import 'features/places/data/places_repository.dart';
import 'features/places/presentation/providers/places_providers.dart';

class UnmappedApp extends ConsumerStatefulWidget {
  const UnmappedApp({super.key});

  @override
  ConsumerState<UnmappedApp> createState() => _UnmappedAppState();
}

/// Also owns the offline sync loop: queued check-ins and reviews are sent after sign-in,
/// whenever the app comes back to the foreground, and every [AppConstants.syncInterval] while pending.
class _UnmappedAppState extends ConsumerState<UnmappedApp> {
  late final AppLifecycleListener _lifecycle = AppLifecycleListener(onResume: _flush);
  Timer? _timer;
  bool _flushing = false;

  @override
  void initState() {
    super.initState();
    _lifecycle;
    _timer = Timer.periodic(AppConstants.syncInterval, (_) {
      if (ref.read(pendingSyncCountProvider) > 0) _flush();
    });
  }

  @override
  void dispose() {
    _timer?.cancel();
    _lifecycle.dispose();
    super.dispose();
  }

  Future<void> _flush() async {
    if (_flushing || ref.read(currentUserIdProvider) == null) return;
    _flushing = true;
    try {
      final sent = await ref.read(placesRepositoryProvider).flushQueue();
      if (sent > 0) ref.invalidate(passportProvider);
    } on Exception catch (e) {
      AppLogger.d('sync: $e');
    } finally {
      _flushing = false;
    }
  }

  @override
  Widget build(BuildContext context) {
    ref.listen(currentUserIdProvider, (_, id) {
      if (id != null) _flush();
    });
    return MaterialApp.router(
      title: AppConstants.appName,
      debugShowCheckedModeBanner: false,
      theme: AppTheme.light(),
      routerConfig: ref.watch(routerProvider),
      // Default for every screen: dark status-bar icons. Photos and dark headers opt
      // into white icons with LightStatusBar / ValleyScene (the innermost region wins).
      builder: (context, child) => AnnotatedRegion<SystemUiOverlayStyle>(
        value: AppOverlay.darkIcons,
        child: child ?? const SizedBox.shrink(),
      ),
    );
  }
}
