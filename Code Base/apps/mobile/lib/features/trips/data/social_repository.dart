import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../../core/constants/api_endpoints.dart';
import '../../../core/constants/storage_keys.dart';
import '../../../core/network/api_client.dart';
import '../../../core/network/offline_first.dart';
import '../../../core/storage/local_cache.dart';
import '../../../shared/models/json.dart';

final socialRepositoryProvider = Provider<SocialRepository>(
  (ref) => SocialRepository(ref.watch(apiClientProvider), ref.watch(localCacheProvider)),
);

/// Opt-in, time-bound, revocable live location share (AGENTS.md §2.6).
class FamilyShare {
  const FamilyShare({
    required this.id,
    required this.tripId,
    required this.code,
    required this.recipientLabel,
    required this.expiresAt,
    required this.isActive,
    this.lastLat,
    this.lastLng,
    this.lastPingAt,
    this.batteryPct,
    this.revokedAt,
  });

  final String id, tripId, code, recipientLabel;
  final DateTime expiresAt;
  final bool isActive;
  final double? lastLat, lastLng;
  final DateTime? lastPingAt;
  final int? batteryPct;
  final DateTime? revokedAt;

  bool get isLive => isActive && revokedAt == null && expiresAt.isAfter(DateTime.now());

  factory FamilyShare.fromJson(Json j) => FamilyShare(
        id: j.str('id'),
        tripId: j.str('trip_id'),
        code: j.str('share_code'),
        recipientLabel: j.str('recipient_label'),
        expiresAt: j.date('expires_at').toLocal(),
        isActive: j.boolean('is_active', true),
        lastLat: j.dblOrNull('last_lat'),
        lastLng: j.dblOrNull('last_lng'),
        lastPingAt: j.dateOrNull('last_ping_at')?.toLocal(),
        batteryPct: (j['battery_pct'] as num?)?.toInt(),
        revokedAt: j.dateOrNull('revoked_at'),
      );
}

class TripMember {
  const TripMember({required this.id, required this.userId, required this.fullName, required this.role, this.avatarUrl});
  final String id, userId, fullName, role;
  final String? avatarUrl;

  bool get isOwner => role == 'owner';

  factory TripMember.fromJson(Json j) => TripMember(
        id: j.str('id'),
        userId: j.str('user_id'),
        fullName: j.str('full_name'),
        role: j.str('role'),
        avatarUrl: j.strOrNull('avatar_url'),
      );
}

class TripPhoto {
  const TripPhoto({required this.id, required this.tripId, required this.imageUrl, this.caption, this.placeId, this.createdAt});
  final String id, tripId, imageUrl;
  final String? caption, placeId;
  final DateTime? createdAt;

  factory TripPhoto.fromJson(Json j) => TripPhoto(
        id: j.str('id'),
        tripId: j.str('trip_id'),
        imageUrl: j.str('image_url'),
        caption: j.strOrNull('caption'),
        placeId: j.strOrNull('place_id'),
        createdAt: j.dateOrNull('created_at'),
      );
}

/// Family live-location shares, group trips and the trip photo album.
class SocialRepository {
  SocialRepository(this._api, this._cache);
  final ApiClient _api;
  final LocalCache _cache;

  OfflineFirst get _offline => OfflineFirst(_cache);

  static List<Json> _list(Object? j) => ((j as List<dynamic>?) ?? const []).cast<Json>();

  // family share
  Future<List<FamilyShare>> shares(String tripId) => _offline.fetch(
        key: StorageKeys.cacheTripShares(tripId),
        remote: () => _api.get<List<dynamic>>(ApiEndpoints.tripShares(tripId)),
        parse: (j) => _list(j).map(FamilyShare.fromJson).toList(),
      );

  Future<FamilyShare> createShare(String tripId, {required String recipient, required int hours}) async =>
      FamilyShare.fromJson(await _api.post<Json>(
        ApiEndpoints.tripShares(tripId),
        body: {'recipient_label': recipient, 'duration_hours': hours},
      ));

  Future<void> revokeShare(String tripId, String shareId) => _api.delete(ApiEndpoints.tripShareRevoke(tripId, shareId));

  Future<FamilyShare> ping(String code, {required double lat, required double lng, int? batteryPct}) async =>
      FamilyShare.fromJson(await _api.post<Json>(
        ApiEndpoints.sharePing(code),
        body: {'lat': lat, 'lng': lng, if (batteryPct != null) 'battery_pct': batteryPct},
      ));

  // group trips
  Future<String> invite(String tripId) async => (await _api.post<Json>(ApiEndpoints.tripInvite(tripId))).str('invite_code');

  /// Joins with an invite code. Returns the trip id.
  Future<String> join(String code) async =>
      (await _api.post<Json>(ApiEndpoints.tripJoin(code.trim().toUpperCase()))).str('trip_id');

  Future<List<TripMember>> members(String tripId) => _offline.fetch(
        key: StorageKeys.cacheTripMembers(tripId),
        remote: () => _api.get<List<dynamic>>(ApiEndpoints.tripMembers(tripId)),
        parse: (j) => _list(j).map(TripMember.fromJson).toList(),
      );

  // album
  Future<List<TripPhoto>> photos(String tripId) => _offline.fetch(
        key: StorageKeys.cacheTripPhotos(tripId),
        remote: () => _api.get<List<dynamic>>(ApiEndpoints.tripPhotos(tripId)),
        parse: (j) => _list(j).map(TripPhoto.fromJson).toList(),
      );

  Future<TripPhoto> addPhoto(String tripId, {required String imageUrl, String? caption}) async =>
      TripPhoto.fromJson(await _api.post<Json>(
        ApiEndpoints.tripPhotos(tripId),
        body: {'image_url': imageUrl, if (caption != null && caption.isNotEmpty) 'caption': caption},
      ));

  Future<void> deletePhoto(String tripId, String photoId) => _api.delete(ApiEndpoints.tripPhoto(tripId, photoId));
}
