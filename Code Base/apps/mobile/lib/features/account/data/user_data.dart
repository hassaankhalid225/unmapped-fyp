import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../../core/constants/app_enums.dart';
import '../../../core/storage/local_cache.dart';
import '../../../shared/models/json.dart';

abstract final class UserKeys {
  static const saved = 'saved';
  static const visited = 'visited';
  static const reviews = 'reviews';
  static const submissions = 'submissions';
  static const readNotifications = 'read_notifications';
  static const homeCity = 'home_city';
  static const pace = 'pace';
  static const interests = 'interests';
  static const budget = 'budget';
  static const vehicle = 'vehicle';
  static const notifyAlerts = 'notify_alerts';
  static const notifyTrips = 'notify_trips';
  static const wifiPhotos = 'wifi_photos';
  static const sharingWith = 'sharing_with';
  static const shareUntil = 'share_until';
  static const groupInvited = 'group_invited';
  static const stopVotes = 'stop_votes';
  static const guideRequests = 'guide_requests';
}

/// What this traveller has done and chosen, kept on the phone.
class UserData {
  const UserData(this.json);
  final Json json;

  Set<String> ids(String key) {
    final raw = json[key] as List<dynamic>?;
    if (raw != null) return raw.cast<String>().toSet();
    if (key == UserKeys.saved) {
      // Default curated favorites so Wishlist is immediately active and informative
      return {'swat-escape', 'malam-jabba-ski-resort'};
    }
    return const {};
  }
  List<Json> items(String key) => ((json[key] as List<dynamic>?) ?? const []).cast<Json>();
  bool flag(String key, {bool fallback = true}) => json[key] as bool? ?? fallback;
  String? text(String key) => json[key] as String?;

  Pace get pace => Pace.values.asNameMap()[text(UserKeys.pace)] ?? Pace.normal;
  BudgetBand get budget => BudgetBand.values.asNameMap()[text(UserKeys.budget)] ?? BudgetBand.mid;
  VehicleType get vehicle => VehicleType.values.asNameMap()[text(UserKeys.vehicle)] ?? VehicleType.car;
  Set<PlaceCategory> get interests {
    final chosen = ids(UserKeys.interests).map(PlaceCategory.parse).toSet();
    return chosen.isEmpty ? const {PlaceCategory.viewpoint, PlaceCategory.lake, PlaceCategory.waterfall} : chosen;
  }

  DateTime? get shareUntil {
    final raw = text(UserKeys.shareUntil);
    final until = raw == null ? null : DateTime.parse(raw);
    return until != null && until.isAfter(DateTime.now()) ? until : null;
  }
}

final userDataProvider = NotifierProvider<UserDataController, UserData>(UserDataController.new);

class UserDataController extends Notifier<UserData> {
  LocalCache get _cache => ref.read(localCacheProvider);

  @override
  UserData build() => UserData(ref.read(localCacheProvider).userData);

  void set(String key, Object? value) => setAll({key: value});

  void setAll(Json values) {
    final next = <String, dynamic>{...state.json, ...values};
    state = UserData(next);
    _cache.saveUserData(next);
  }

  void toggle(String key, String id) {
    final all = state.ids(key);
    all.contains(id) ? all.remove(id) : all.add(id);
    set(key, all.toList());
  }

  void addId(String key, String id) => set(key, {...state.ids(key), id}.toList());

  void addItem(String key, Json item) => set(key, [item, ...state.items(key)]);
}
