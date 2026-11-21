import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../../auth/presentation/providers/auth_controller.dart';
import '../../data/bookings_repository.dart';

/// The traveller's guide and experience bookings.
final myBookingsProvider = FutureProvider.autoDispose<List<Booking>>((ref) {
  ref.watch(currentUserIdProvider);
  return ref.watch(bookingsRepositoryProvider).mine();
});
