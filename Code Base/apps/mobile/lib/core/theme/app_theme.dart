import 'package:flutter/material.dart';

import 'app_colors.dart';
import 'app_motion.dart';
import 'app_spacing.dart';
import 'app_typography.dart';

/// Light only for now: the dark palette has not been designed yet.
abstract final class AppTheme {
  static ThemeData light() {
    final scheme = ColorScheme.fromSeed(
      seedColor: AppColors.teal,
      primary: AppColors.teal,
      onPrimary: AppColors.white,
      secondary: AppColors.marigold,
      onSecondary: AppColors.ink,
      surface: AppColors.white,
      onSurface: AppColors.ink,
      error: AppColors.danger,
    );
    final text = AppTypography.textTheme(AppColors.ink, AppColors.muted);
    final fieldBorder = OutlineInputBorder(borderRadius: AppRadius.field, borderSide: BorderSide.none);
    OutlineInputBorder edge(Color c) =>
        OutlineInputBorder(borderRadius: AppRadius.field, borderSide: BorderSide(color: c, width: 2));

    return ThemeData(
      useMaterial3: true,
      colorScheme: scheme,
      scaffoldBackgroundColor: AppColors.snow,
      textTheme: text,
      dividerColor: AppColors.line,
      splashFactory: InkSparkle.splashFactory,
      appBarTheme: AppBarTheme(
        backgroundColor: AppColors.snow,
        foregroundColor: AppColors.ink,
        elevation: 0,
        scrolledUnderElevation: 0,
        centerTitle: false,
        titleTextStyle: text.headlineSmall,
      ),
      cardTheme: CardThemeData(
        color: AppColors.white,
        elevation: 0,
        margin: EdgeInsets.zero,
        shape: RoundedRectangleBorder(borderRadius: AppRadius.card),
      ),
      filledButtonTheme: FilledButtonThemeData(
        style: FilledButton.styleFrom(
          minimumSize: const Size.fromHeight(AppSizes.buttonHeight),
          shape: RoundedRectangleBorder(borderRadius: AppRadius.button),
          textStyle: text.labelLarge,
          animationDuration: AppMotion.fast,
        ),
      ),
      outlinedButtonTheme: OutlinedButtonThemeData(
        style: OutlinedButton.styleFrom(
          minimumSize: const Size.fromHeight(AppSizes.buttonHeight),
          foregroundColor: AppColors.teal,
          shape: RoundedRectangleBorder(borderRadius: AppRadius.button),
          side: const BorderSide(color: AppColors.teal, width: 2),
          textStyle: text.labelLarge,
        ),
      ),
      textButtonTheme: TextButtonThemeData(
        style: TextButton.styleFrom(foregroundColor: AppColors.teal, textStyle: text.labelMedium),
      ),
      inputDecorationTheme: InputDecorationTheme(
        filled: true,
        fillColor: AppColors.white,
        contentPadding: const EdgeInsets.symmetric(horizontal: AppSpacing.md, vertical: AppSpacing.md + 2),
        hintStyle: text.bodyLarge?.copyWith(color: AppColors.muted),
        border: fieldBorder,
        enabledBorder: fieldBorder,
        focusedBorder: edge(AppColors.teal),
        errorBorder: edge(AppColors.danger),
        focusedErrorBorder: edge(AppColors.danger),
        errorStyle: text.bodySmall?.copyWith(color: AppColors.dangerText, fontWeight: FontWeight.w600),
      ),
      sliderTheme: const SliderThemeData(
        activeTrackColor: AppColors.teal,
        thumbColor: AppColors.teal,
        inactiveTrackColor: AppColors.contour,
      ),
      bottomSheetTheme: const BottomSheetThemeData(
        backgroundColor: AppColors.snow,
        shape: RoundedRectangleBorder(borderRadius: AppRadius.sheet),
        showDragHandle: true,
        dragHandleColor: AppColors.contour,
      ),
      snackBarTheme: SnackBarThemeData(
        behavior: SnackBarBehavior.floating,
        backgroundColor: AppColors.ink,
        contentTextStyle: text.bodyMedium?.copyWith(color: AppColors.white),
        shape: RoundedRectangleBorder(borderRadius: AppRadius.card),
      ),
      dialogTheme: DialogThemeData(
        backgroundColor: AppColors.white,
        shape: RoundedRectangleBorder(borderRadius: AppRadius.card),
        titleTextStyle: text.headlineSmall,
      ),
      popupMenuTheme: PopupMenuThemeData(
        color: AppColors.white,
        shape: RoundedRectangleBorder(borderRadius: AppRadius.card),
        textStyle: text.bodyLarge,
      ),
    );
  }
}
