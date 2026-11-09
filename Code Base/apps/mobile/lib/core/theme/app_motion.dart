import 'package:flutter/animation.dart';

/// Every duration and curve in the app (design tokens → `motion`).
abstract final class AppMotion {
  static const fast = Duration(milliseconds: 150);
  static const base = Duration(milliseconds: 280);
  static const page = Duration(milliseconds: 420);
  static const reveal = Duration(milliseconds: 460);
  static const intro = Duration(milliseconds: 1100);
  static const loop = Duration(milliseconds: 2600);
  static const shimmer = Duration(milliseconds: 1300);
  static const splashHold = Duration(milliseconds: 1400);
  static const staggerStep = Duration(milliseconds: 70);
  static const searchDebounce = Duration(milliseconds: 300);

  /// Keeps "Building your trip" on screen long enough to read.
  static const minGenerating = Duration(milliseconds: 1500);

  static const standard = Cubic(0.2, 0.8, 0.2, 1);
  static const exit = Curves.easeInCubic;
  static const pop = Curves.elasticOut;

  static const pageShift = 0.08;
  static const pageShiftBehind = 0.05;
  static const pageDimBehind = 0.6;
  static const riseShift = 0.12;
  static const revealOffset = 24.0;
  static const pressScale = 0.97;
  static const parallaxSun = 0.18;
  static const parallaxFar = 0.05;
  static const parallaxMid = 0.1;

  static String regionHero(String slug) => 'region-scene-$slug';
}
