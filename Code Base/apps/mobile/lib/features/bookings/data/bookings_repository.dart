import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../../core/constants/api_endpoints.dart';
import '../../../core/constants/storage_keys.dart';
import '../../../core/network/api_client.dart';
import '../../../core/network/offline_first.dart';
import '../../../core/storage/local_cache.dart';
import '../../../shared/models/json.dart';

final bookingsRepositoryProvider = Provider<BookingsRepository>(
  (ref) => BookingsRepository(ref.watch(apiClientProvider), ref.watch(localCacheProvider)),
);

enum BookingType { guide, experience }

/// BookingOut. Prices are integer PKR and computed by the server.
class Booking {
  const Booking({
    required this.id,
    required this.code,
    required this.type,
    required this.startDate,
    required this.guests,
    required this.days,
    required this.totalPkr,
    required this.status,
    this.itemTitle,
    this.notes,
    this.createdAt,
  });

  final String id, code;
  final BookingType type;
  final DateTime startDate;
  final int guests, days, totalPkr;
  final String status;
  final String? itemTitle, notes;
  final DateTime? createdAt;

  static const cancellable = {'pending', 'confirmed'};
  bool get canCancel => cancellable.contains(status);

  factory Booking.fromJson(Json j) => Booking(
        id: j.str('id'),
        code: j.str('booking_code'),
        type: BookingType.values.asNameMap()[j.str('booking_type')] ?? BookingType.experience,
        startDate: j.date('start_date'),
        guests: j.integer('guests', 1),
        days: j.integer('days', 1),
        totalPkr: j.integer('total_pkr'),
        status: j.str('status'),
        itemTitle: j.strOrNull('item_title'),
        notes: j.strOrNull('notes'),
        createdAt: j.dateOrNull('created_at'),
      );
}

/// POST/GET /bookings and PATCH /bookings/{id}/cancel.
class BookingsRepository {
  BookingsRepository(this._api, this._cache);
  final ApiClient _api;
  final LocalCache _cache;

  Future<Booking> book({
    required BookingType type,
    required String targetId,
    required DateTime startDate,
    int guests = 1,
    int days = 1,
    String? notes,
  }) async =>
      Booking.fromJson(await _api.post<Json>(ApiEndpoints.bookings, body: {
        'booking_type': type.name,
        if (type == BookingType.guide) 'guide_id': targetId else 'experience_id': targetId,
        'start_date': startDate.toIso8601String().substring(0, 10),
        'guests': guests,
        'days': days,
        if (notes != null && notes.isNotEmpty) 'notes': notes,
      }));

  Future<List<Booking>> mine() => OfflineFirst(_cache).fetch(
        key: StorageKeys.cacheBookings,
        remote: () => _api.get<List<dynamic>>(ApiEndpoints.bookings),
        parse: (j) => ((j as List<dynamic>?) ?? const []).cast<Json>().map(Booking.fromJson).toList(),
      );

  Future<Booking> cancel(String id) async => Booking.fromJson(await _api.patch<Json>(ApiEndpoints.bookingCancel(id)));
}
