import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:unmapped/core/constants/app_strings.dart';
import 'package:unmapped/core/widgets/badges.dart';
import 'package:unmapped/core/widgets/state_views.dart';
import 'package:unmapped/features/home/data/experiences_data.dart';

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

  test('ExperiencesData contains rich Pakistan tours', () {
    expect(ExperiencesData.all.length, greaterThanOrEqualTo(5));
    for (final exp in ExperiencesData.all) {
      expect(exp.title.isNotEmpty, isTrue);
      expect(exp.pricePkr, greaterThan(0));
      expect(exp.days, greaterThan(0));
      expect(exp.itineraryDays.isNotEmpty, isTrue);
      expect(exp.inclusions.isNotEmpty, isTrue);
    }
  });

  test('Popular destinations point to valid experiences', () {
    expect(ExperiencesData.popularDestinations.isNotEmpty, isTrue);
    for (final dest in ExperiencesData.popularDestinations) {
      final exp = ExperiencesData.byId(dest.experienceId);
      expect(exp.id, equals(dest.experienceId));
    }
  });
}
