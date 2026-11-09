import 'package:flutter/widgets.dart';

/// 4-pt spacing scale + radii (from design tokens).
abstract final class AppSpacing {
  static const xxs = 4.0;
  static const xs = 8.0;
  static const sm = 12.0;
  static const md = 16.0;
  static const lg = 20.0;
  static const xl = 24.0;
  static const xxl = 32.0;
  static const xxxl = 48.0;

  static const screenPadding = EdgeInsets.symmetric(horizontal: lg);
  static const cardPadding = EdgeInsets.all(md);
  static const minTapTarget = 48.0;

  static const gapXs = SizedBox(height: xs, width: xs);
  static const gapSm = SizedBox(height: sm, width: sm);
  static const gapMd = SizedBox(height: md, width: md);
  static const gapLg = SizedBox(height: lg, width: lg);
  static const gapXl = SizedBox(height: xl, width: xl);
}

abstract final class AppRadius {
  static const sm = 8.0;
  static const md = 14.0;
  static const lg = 18.0;
  static const xl = 26.0;
  static const pill = 999.0;

  static final card = BorderRadius.circular(lg);
  static final field = BorderRadius.circular(md + 2);
  static final button = BorderRadius.circular(pill);
  static final chip = BorderRadius.circular(pill);
  static const sheet = BorderRadius.vertical(top: Radius.circular(xl));
}

/// Fixed component sizes, kept here so widgets carry no magic numbers.
abstract final class AppSizes {
  static const buttonHeight = 58.0;
  static const pillHeight = 44.0;
  static const roundButton = 44.0;
  static const navHeight = 62.0;
  static const navClearance = 96.0;
  static const fabClearance = 170.0;
  static const exploreHero = 340.0;
  static const searchBar = 56.0;
  static const regionCardHeight = 164.0;
  static const tileIcon = 46.0;
  static const authHeader = 230.0;
  static const planHeader = 190.0;
  static const placeHeader = 250.0;
  static const sheetOverlap = 26.0;
  static const tripScene = 124.0;
  static const pickerMap = 170.0;
  static const milestoneWidth = 44.0;
  static const milestoneHeight = 56.0;
  static const milestoneTop = 24.0;
  static const roadWidth = 16.0;
  static const roadRowHeight = 92.0;
  static const pinWidth = 28.0;
  static const pinHeight = 34.0;
  static const dayPill = 50.0;
  static const paceCard = 92.0;
  static const monthCell = 32.0;
  static const star = 44.0;
}
