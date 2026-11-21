import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:unmapped/core/constants/app_strings.dart';
import 'package:unmapped/core/widgets/badges.dart';
import 'package:unmapped/core/widgets/state_views.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:unmapped/core/network/api_exception.dart';
import 'package:unmapped/features/bookings/data/bookings_repository.dart';
import 'package:unmapped/features/bookings/presentation/providers/bookings_providers.dart';
import 'package:unmapped/features/bookings/presentation/screens/my_bookings_screen.dart';

Widget wrap(Widget child) => MaterialApp(home: Scaffold(body: Center(child: child)));

void main() {
  testWidgets('HiddenBadge shows label unless compact', (t) async {
    await t.pumpWidget(wrap(const HiddenBadge()));
    expect(find.text(AppStrings.hidden), findsOneWidget);
    await t.pumpWidget(wrap(const HiddenBadge(compact: true)));
    expect(find.text(AppStrings.hidden), findsNothing);
  });

  testWidgets('CredibilityPill renders percentage', (t) async {
    await t.pumpWidget(wrap(const CredibilityPill(value: 0.86)));
    expect(find.text('86%'), findsOneWidget);
  });

  testWidgets('ErrorView retry calls back', (t) async {
    var tapped = false;
    await t.pumpWidget(wrap(ErrorView(message: 'x', onRetry: () => tapped = true)));
    await t.tap(find.text(AppStrings.retry));
    expect(tapped, isTrue);
  });

  testWidgets('MyBookingsScreen shows live bookings and empty state', (t) async {
    final booking = Booking.fromJson({
      'id': 'b1',
      'booking_code': 'UNM-1234',
      'booking_type': 'guide',
      'item_title': 'Tariq Swati',
      'start_date': '2027-01-02',
      'guests': 1,
      'days': 2,
      'total_pkr': 13000,
      'status': 'confirmed',
    });
    await t.pumpWidget(ProviderScope(
      overrides: [myBookingsProvider.overrideWith((_) async => [booking])],
      child: const MaterialApp(home: MyBookingsScreen()),
    ));
    await t.pumpAndSettle();
    expect(find.text('Tariq Swati'), findsOneWidget);
    expect(find.text(AppStrings.cancelBooking), findsOneWidget);

    await t.pumpWidget(ProviderScope(
      key: UniqueKey(),
      overrides: [myBookingsProvider.overrideWith((_) async => <Booking>[])],
      child: const MaterialApp(home: MyBookingsScreen()),
    ));
    await t.pumpAndSettle();
    expect(find.text(AppStrings.noBookings), findsOneWidget);
  });

  testWidgets('AsyncValueView shows the API message with retry', (t) async {
    var retried = false;
    await t.pumpWidget(wrap(AsyncValueView<int>(
      value: const AsyncError(ApiException('Server says no'), StackTrace.empty),
      onRetry: () => retried = true,
      data: (_) => const SizedBox(),
    )));
    expect(find.text('Server says no'), findsOneWidget);
    await t.tap(find.text(AppStrings.retry));
    expect(retried, isTrue);
  });
}
