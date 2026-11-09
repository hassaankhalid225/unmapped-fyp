import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:unmapped/core/constants/app_strings.dart';
import 'package:unmapped/core/widgets/badges.dart';
import 'package:unmapped/core/widgets/state_views.dart';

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
}
