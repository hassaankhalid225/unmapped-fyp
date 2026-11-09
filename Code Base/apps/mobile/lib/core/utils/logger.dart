import 'dart:developer' as dev;

/// Single logging entry point (no `print`). Swap to Sentry breadcrumbs later.
abstract final class AppLogger {
  static void d(String msg, [Object? data]) => dev.log(data == null ? msg : '$msg $data', name: 'unmapped');
  static void e(String msg, Object error, [StackTrace? st]) =>
      dev.log(msg, name: 'unmapped', error: error, stackTrace: st, level: 1000);
}
