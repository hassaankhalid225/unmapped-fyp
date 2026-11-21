import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../../core/constants/storage_keys.dart';
import '../../../core/storage/local_cache.dart';
import '../../../shared/models/json.dart';

export '../../../core/constants/storage_keys.dart' show DeviceSettingsKeys;

/// Toggles that belong to this phone, not the account (notifications, language, data saving).
class DeviceSettings {
  const DeviceSettings(this.json);
  final Json json;

  bool flag(String key, {bool fallback = true}) => json[key] as bool? ?? fallback;

  bool get notifyAlerts => flag(DeviceSettingsKeys.notifyAlerts);
  bool get notifyTrips => flag(DeviceSettingsKeys.notifyTrips);
  bool get wifiPhotos => flag(DeviceSettingsKeys.wifiPhotos, fallback: false);
  bool get urdu => flag(DeviceSettingsKeys.langUr, fallback: false);
}

final deviceSettingsProvider = NotifierProvider<DeviceSettingsController, DeviceSettings>(DeviceSettingsController.new);

class DeviceSettingsController extends Notifier<DeviceSettings> {
  @override
  DeviceSettings build() => DeviceSettings(ref.read(localCacheProvider).deviceSettings);

  void set(String key, bool value) {
    final next = <String, dynamic>{...state.json, key: value};
    state = DeviceSettings(next);
    ref.read(localCacheProvider).saveDeviceSettings(next);
  }
}
