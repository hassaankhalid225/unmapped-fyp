import 'package:flutter/services.dart';
import 'package:flutter/widgets.dart';

import 'app_colors.dart';

/// Status-bar styles. Both platforms need their own flag: Android reads
/// `statusBarIconBrightness` (the icon colour), iOS reads `statusBarBrightness`
/// (the background brightness, so the opposite value).
abstract final class AppOverlay {
  /// Dark icons, for white / light screens. The app-wide default.
  static const darkIcons = SystemUiOverlayStyle(
    statusBarColor: AppColors.transparent,
    statusBarIconBrightness: Brightness.dark,
    statusBarBrightness: Brightness.light,
  );

  /// White icons, for photos, scenes and dark headers under the status bar.
  static const lightIcons = SystemUiOverlayStyle(
    statusBarColor: AppColors.transparent,
    statusBarIconBrightness: Brightness.light,
    statusBarBrightness: Brightness.dark,
  );
}

/// Gives white status-bar icons only while [child] sits under the status bar;
/// once it scrolls away the app default (dark icons) takes over again.
class LightStatusBar extends StatelessWidget {
  const LightStatusBar({super.key, required this.child});
  final Widget child;

  @override
  Widget build(BuildContext context) =>
      AnnotatedRegion<SystemUiOverlayStyle>(value: AppOverlay.lightIcons, child: child);
}
