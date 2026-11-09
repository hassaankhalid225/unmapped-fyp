import 'package:flutter/material.dart';
import 'package:flutter/services.dart';

import '../constants/asset_paths.dart';
import '../theme/app_colors.dart';
import '../theme/app_motion.dart';

enum SceneKind {
  peaks(AssetPaths.sceneKalam),
  lake(AssetPaths.sceneLake),
  waterfall(AssetPaths.sceneWaterfall),
  murree(AssetPaths.sceneMurree),
  forest(AssetPaths.sceneGaliyat);

  const SceneKind(this.asset);
  final String asset;

  /// Picks the matching valley from a region slug or a trip title.
  static SceneKind forText(String? text) =>
      (text ?? 'swat').toLowerCase().contains('swat') ? SceneKind.peaks : SceneKind.murree;
}

/// Where the darkening goes, so text placed on the photo stays readable.
enum SceneScrim { none, top, bottom }

/// Full-bleed real photograph bundled with the app (credits: AppConstants).
/// `rise` (0 to 1) plays the settle-in; `shift` adds sideways parallax.
class ValleyScene extends StatelessWidget {
  const ValleyScene({
    super.key,
    this.kind = SceneKind.peaks,
    this.scrim = SceneScrim.none,
    this.dim = false,
    this.ground,
    this.rise = 1,
    this.shift = 0,
  });

  final SceneKind kind;
  final SceneScrim scrim;
  final bool dim;
  final Color? ground;
  final double rise;
  final double shift;

  static const _settleZoom = 0.12;
  static const _shiftZoom = 1.12;
  static const _shiftTravel = 0.05;
  static const _scrimStop = 0.6;

  @override
  Widget build(BuildContext context) {
    final photo = Transform.scale(
      scale: (shift == 0 ? 1 : _shiftZoom) + (1 - rise) * _settleZoom,
      child: FractionalTranslation(
        translation: Offset(-shift * _shiftTravel, 0),
        child: Image.asset(kind.asset, fit: BoxFit.cover, width: double.infinity, height: double.infinity),
      ),
    );
    final layered = ClipRect(
      child: Stack(
        fit: StackFit.expand,
        children: [
          ColoredBox(color: AppColors.tealDeep, child: Opacity(opacity: rise.clamp(0, 1), child: photo)),
          if (dim) const ColoredBox(color: AppColors.photoDim),
          if (scrim != SceneScrim.none)
            DecoratedBox(
              decoration: BoxDecoration(
                gradient: LinearGradient(
                  begin: scrim == SceneScrim.top ? Alignment.topCenter : Alignment.bottomCenter,
                  end: scrim == SceneScrim.top ? Alignment.bottomCenter : Alignment.topCenter,
                  stops: const [0, _scrimStop],
                  colors: const [AppColors.photoScrim, AppColors.transparent],
                ),
              ),
            ),
          if (ground != null) CustomPaint(painter: _GroundPainter(ground!)),
        ],
      ),
    );
    if (scrim != SceneScrim.top && !dim) return layered;
    return AnnotatedRegion<SystemUiOverlayStyle>(
      value: const SystemUiOverlayStyle(
        statusBarColor: AppColors.transparent,
        statusBarIconBrightness: Brightness.light,
      ),
      child: layered,
    );
  }
}

/// Plays the photo's settle-in once, then holds.
class AnimatedValleyScene extends StatelessWidget {
  const AnimatedValleyScene({super.key, this.kind = SceneKind.peaks, this.scrim = SceneScrim.none, this.ground});
  final SceneKind kind;
  final SceneScrim scrim;
  final Color? ground;

  @override
  Widget build(BuildContext context) {
    final still = MediaQuery.disableAnimationsOf(context);
    return TweenAnimationBuilder<double>(
      tween: Tween(begin: still ? 1 : 0, end: 1),
      duration: AppMotion.intro,
      curve: AppMotion.standard,
      builder: (_, t, __) => ValleyScene(kind: kind, scrim: scrim, ground: ground, rise: t),
    );
  }
}

class _GroundPainter extends CustomPainter {
  const _GroundPainter(this.color);
  final Color color;

  @override
  void paint(Canvas canvas, Size s) {
    canvas.drawPath(
      Path()
        ..moveTo(0, s.height + 1)
        ..lineTo(0, s.height * 0.92)
        ..cubicTo(s.width * 0.2, s.height * 0.85, s.width * 0.34, s.height * 0.96, s.width * 0.53, s.height * 0.89)
        ..cubicTo(s.width * 0.72, s.height * 0.83, s.width * 0.88, s.height * 0.86, s.width, s.height * 0.91)
        ..lineTo(s.width, s.height + 1)
        ..close(),
      Paint()..color = color,
    );
  }

  @override
  bool shouldRepaint(_GroundPainter old) => old.color != color;
}
