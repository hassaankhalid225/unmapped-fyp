import 'package:flutter/material.dart';

/// Generated from `App Design/design-tokens.json` — edit the tokens file first,
/// then mirror the change here. Never hardcode Color(0x…) in widgets.
abstract final class AppColors {
  // Brand
  static const teal = Color(0xFF1B4332); // actions, selected states (Luxury Forest Green)
  static const forestGreen = Color(0xFF1B4332);
  static const forestGreenDark = Color(0xFF133527);
  static const forestGreenLight = Color(0xFF2D6A4F);
  static const tealDeep = Color(0xFF133527);
  static const tealMid = Color(0xFF2D6A4F);
  static const tealSoft = Color(0xFF52B788);
  static const tealMist = Color(0xFFEAF2ED);
  static const marigold = Color(0xFFF59E0B); // discovery, ratings, stars
  static const marigoldSoft = Color(0xFFFEF3C7);
  static const coral = Color(0xFFFF6B4A); // scene sun only
  static const gold = Color(0xFFF59E0B);
  static const star = Color(0xFFF59E0B);

  // Neutrals
  static const ink = Color(0xFF111827);
  static const muted = Color(0xFF6B7280);
  static const mutedLight = Color(0xFF9CA3AF);
  static const line = Color(0xFFE5E7EB);
  static const cardBorder = Color(0xFFF0F2F1);
  static const contour = Color(0xFFD1D5DB);
  static const snow = Color(0xFFF8F9FA); // app background
  static const white = Color(0xFFFFFFFF);
  static const lightGrey = Color(0xFFF3F4F6);
  static const surfaceGrey = Color(0xFFF7F8F9);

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
