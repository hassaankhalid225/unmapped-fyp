import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:unmapped/core/theme/app_overlay.dart';

void main() {
  testWidgets('dark icons by default, white only while a photo header is under the status bar', (tester) async {
    final scroll = ScrollController();
    await tester.pumpWidget(
      MaterialApp(
        builder: (context, child) => AnnotatedRegion<SystemUiOverlayStyle>(value: AppOverlay.darkIcons, child: child!),
        home: Scaffold(
          body: ListView(
            controller: scroll,
            children: [
              LightStatusBar(child: Container(height: 300, color: Colors.black)),
              Container(height: 2000, color: Colors.white),
            ],
          ),
        ),
      ),
    );
    await tester.pump();
    expect(SystemChrome.latestStyle?.statusBarIconBrightness, Brightness.light);
    expect(SystemChrome.latestStyle?.statusBarBrightness, Brightness.dark); // iOS

    scroll.jumpTo(600);
    await tester.pump();
    expect(SystemChrome.latestStyle?.statusBarIconBrightness, Brightness.dark);
    expect(SystemChrome.latestStyle?.statusBarBrightness, Brightness.light); // iOS
  });
}
