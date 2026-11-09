import 'package:flutter/material.dart';
import 'package:google_fonts/google_fonts.dart';

/// Type scale (design tokens → `typography`).
/// Bricolage Grotesque for display; Hanken Grotesk for reading and controls.
abstract final class AppTypography {
  static TextTheme textTheme(Color ink, Color muted) {
    TextStyle d(double size, double height, {double ls = 0}) => GoogleFonts.bricolageGrotesque(
          fontSize: size,
          fontWeight: FontWeight.w800,
          height: height,
          letterSpacing: ls,
          color: ink,
        );
    TextStyle s(double size, FontWeight w, double height, {Color? c, double ls = 0}) => GoogleFonts.hankenGrotesk(
          fontSize: size,
          fontWeight: w,
          height: height,
          letterSpacing: ls,
          color: c ?? ink,
        );

    return TextTheme(
      displayLarge: d(46, 0.98, ls: -1.4),
      displayMedium: d(38, 1.02, ls: -1),
      displaySmall: d(30, 1.05, ls: -0.8),
      headlineMedium: d(25, 1.1, ls: -0.3),
      headlineSmall: d(21, 1.15, ls: -0.3),
      titleLarge: d(18, 1.2),
      titleMedium: s(16, FontWeight.w700, 1.3),
      titleSmall: s(14, FontWeight.w700, 1.3),
      bodyLarge: s(16, FontWeight.w400, 1.5),
      bodyMedium: s(14, FontWeight.w500, 1.45),
      bodySmall: s(13, FontWeight.w400, 1.4, c: muted),
      labelLarge: d(18, 1.2),
      labelMedium: s(14, FontWeight.w700, 1.2),
      labelSmall: s(12, FontWeight.w700, 1.2),
    );
  }
}
