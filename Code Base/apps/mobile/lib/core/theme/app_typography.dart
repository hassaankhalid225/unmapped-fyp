import 'package:flutter/material.dart';
import 'package:google_fonts/google_fonts.dart';

/// Type scale (design tokens → `typography`).
/// Playfair Display for luxury serif display; Plus Jakarta Sans for reading and controls.
abstract final class AppTypography {
  static TextTheme textTheme(Color ink, Color muted) {
    TextStyle d(double size, double height, {FontWeight w = FontWeight.w700, double ls = 0, Color? c}) =>
        GoogleFonts.playfairDisplay(
          fontSize: size,
          fontWeight: w,
          height: height,
          letterSpacing: ls,
          color: c ?? ink,
        );
    TextStyle s(double size, FontWeight w, double height, {Color? c, double ls = 0}) =>
        GoogleFonts.plusJakartaSans(
          fontSize: size,
          fontWeight: w,
          height: height,
          letterSpacing: ls,
          color: c ?? ink,
        );

    return TextTheme(
      displayLarge: d(40, 1.05, ls: -1.0),
      displayMedium: d(32, 1.1, ls: -0.6),
      displaySmall: d(26, 1.15, ls: -0.4),
      headlineMedium: d(22, 1.2, ls: -0.2),
      headlineSmall: d(20, 1.25, ls: -0.2),
      titleLarge: s(18, FontWeight.w700, 1.3),
      titleMedium: s(16, FontWeight.w600, 1.3),
      titleSmall: s(14, FontWeight.w600, 1.3),
      bodyLarge: s(15, FontWeight.w400, 1.5),
      bodyMedium: s(14, FontWeight.w400, 1.45),
      bodySmall: s(12, FontWeight.w400, 1.4, c: muted),
      labelLarge: s(16, FontWeight.w700, 1.2),
      labelMedium: s(13, FontWeight.w600, 1.2),
      labelSmall: s(11, FontWeight.w600, 1.2),
    );
  }

  /// Luxury Editorial Serif for hero headlines (e.g. "Go beyond the map.")
  static TextStyle serif({
    required double size,
    FontWeight weight = FontWeight.w700,
    double height = 1.1,
    Color color = Colors.white,
    double letterSpacing = -0.5,
  }) =>
      GoogleFonts.playfairDisplay(
        fontSize: size,
        fontWeight: weight,
        height: height,
        color: color,
        letterSpacing: letterSpacing,
      );

  /// Clean Sans for modern UI controls, chips, metadata
  static TextStyle sans({
    required double size,
    FontWeight weight = FontWeight.w500,
    double height = 1.3,
    Color? color,
    double letterSpacing = 0,
  }) =>
      GoogleFonts.plusJakartaSans(
        fontSize: size,
        fontWeight: weight,
        height: height,
        color: color,
        letterSpacing: letterSpacing,
      );
}
