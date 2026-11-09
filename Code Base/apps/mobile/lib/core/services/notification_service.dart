import 'package:flutter_local_notifications/flutter_local_notifications.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../constants/app_constants.dart';

final notificationServiceProvider = Provider<NotificationService>((_) => NotificationService());

/// Notifications shown by the phone itself; no push server is involved.
class NotificationService {
  final _plugin = FlutterLocalNotificationsPlugin();
  var _ready = false;
  var _nextId = 0;

  static const _details = NotificationDetails(
    android: AndroidNotificationDetails(
      AppConstants.notificationChannelId,
      AppConstants.notificationChannelName,
      importance: Importance.high,
      priority: Priority.high,
    ),
    iOS: DarwinNotificationDetails(),
  );

  Future<void> _init() async {
    if (_ready) return;
    await _plugin.initialize(
      const InitializationSettings(
        android: AndroidInitializationSettings(AppConstants.notificationIcon),
        iOS: DarwinInitializationSettings(),
      ),
    );
    await _plugin
        .resolvePlatformSpecificImplementation<AndroidFlutterLocalNotificationsPlugin>()
        ?.requestNotificationsPermission();
    _ready = true;
  }

  Future<void> show(String title, String body) async {
    await _init();
    await _plugin.show(_nextId++, title, body, _details);
  }
}
