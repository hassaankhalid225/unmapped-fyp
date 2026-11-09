import 'package:flutter/material.dart';

/// Generated from `App Design/design-tokens.json` — edit the tokens file first,
/// then mirror the change here. Never hardcode Color(0x…) in widgets.
abstract final class AppColors {
  // Brand
  static const teal = Color(0xFF0B6E6E); // actions, selected states
  static const tealDeep = Color(0xFF0B5F5C);
  static const tealMid = Color(0xFF11897F);
  static const tealSoft = Color(0xFF4FB3A5);
  static const tealMist = Color(0xFFDDF1EC);
  static const marigold = Color(0xFFFFC24B); // discovery: hidden spots, main journey actions
  static const marigoldSoft = Color(0xFFFFE9C2);
  static const coral = Color(0xFFFF6B4A); // scene sun only

  // Neutrals
  static const ink = Color(0xFF10302F);
  static const muted = Color(0xFF46635F);
  static const line = Color(0xFFE3F0EC);
  static const contour = Color(0xFFBCDFD6);
  static const snow = Color(0xFFF3FBF9); // app background
  static const white = Color(0xFFFFFFFF);

  // Scene details
  static const asphalt = Color(0xFF2C4A48);
  static const river = Color(0xFF8FD0DC);

  // Semantic
  static const success = Color(0xFF2E9E6A);
  static const warning = Color(0xFFB7791F);
  static const danger = Color(0xFFC8372D);
  static const dangerText = Color(0xFFB02E25);
  static const info = Color(0xFF2F7FD1);

  // Overlays
  static const scrim = Color(0x8010302F);
  static const shadow = Color(0x3310302F);
  static const transparent = Color(0x00000000);
  static const photoScrim = Color(0xB310302F);
  static const photoDim = Color(0x990B5F5C);

  /// One colour per itinerary day (polyline).
  static const dayPalette = <Color>[
    teal,
    coral,
    info,
    Color(0xFF8E44AD),
    Color(0xFFC0392B),
    tealMid,
    warning,
    asphalt,
    Color(0xFFD81B60),
    Color(0xFF5D4037),
  ];

  static Color forDay(int dayIndex) => dayPalette[dayIndex % dayPalette.length];

  static Color forSeverity(String severity) => switch (severity) {
        'danger' => danger,
        'warning' => warning,
        _ => info,
      };
}
