import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../../../core/constants/app_strings.dart';
import '../../../../core/constants/asset_paths.dart';
import '../../../../core/network/api_exception.dart';
import '../../../../core/theme/app_colors.dart';
import '../../../../core/theme/app_spacing.dart';
import '../../../../core/widgets/controls.dart';
import '../../../../core/widgets/motion.dart';
import '../../../../core/widgets/valley_scene.dart';
import '../providers/auth_controller.dart';

/// Shared scaffold for login/register.
class AuthScaffold extends StatelessWidget {
  const AuthScaffold({super.key, required this.title, required this.subtitle, required this.children});
  final String title;
  final String subtitle;
  final List<Widget> children;

  @override
  Widget build(BuildContext context) {
    final text = Theme.of(context).textTheme;
    return Scaffold(
      body: SingleChildScrollView(
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            const SizedBox(height: AppSizes.authHeader, child: AnimatedValleyScene(ground: AppColors.snow)),
            Padding(
              padding: const EdgeInsets.fromLTRB(AppSpacing.xl, 0, AppSpacing.xl, AppSpacing.xl),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.stretch,
                children: [
                  Reveal(
                    child: Align(
                      alignment: Alignment.centerLeft,
                      child: Container(
                        margin: const EdgeInsets.only(bottom: AppSpacing.md),
                        padding: const EdgeInsets.all(10),
                        decoration: BoxDecoration(
                          color: AppColors.forestGreenLight,
                          borderRadius: BorderRadius.circular(16),
                          boxShadow: const [
                            BoxShadow(
                              color: AppColors.shadow,
                              blurRadius: 10,
                              offset: Offset(0, 4),
                            ),
                          ],
                        ),
                        child: Image.asset(
                          AssetPaths.logoMark,
                          width: 36,
                          height: 36,
                        ),
                      ),
                    ),
                  ),
                  Reveal(index: 1, child: Text(title, style: text.displayMedium)),
                  AppSpacing.gapXs,
                  Reveal(index: 2, child: Text(subtitle, style: text.bodyLarge?.copyWith(color: AppColors.muted))),
                  AppSpacing.gapXl,
                  for (final (i, c) in children.indexed) Reveal(index: i + 3, child: c),
                ],
              ),
            ),
          ],
        ),
      ),
    );
  }
}

class GoogleButton extends ConsumerStatefulWidget {
  const GoogleButton({super.key});

  @override
  ConsumerState<GoogleButton> createState() => _GoogleButtonState();
}

class _GoogleButtonState extends ConsumerState<GoogleButton> {
  bool _open = false;

  Future<void> _tap() async {
    setState(() => _open = true);
    try {
      await ref.read(authControllerProvider.notifier).continueWithGoogle();
    } on ApiException catch (e) {
      if (mounted) showSnack(context, e.message);
    } on PlatformException {
      if (mounted) showSnack(context, AppStrings.googleFailed);
    } finally {
      if (mounted) setState(() => _open = false);
    }
  }

  @override
  Widget build(BuildContext context) => Pressable(
        label: AppStrings.continueGoogle,
        onTap: _open ? null : _tap,
        child: Container(
          height: AppSizes.buttonHeight,
          decoration: BoxDecoration(
            color: AppColors.white,
            borderRadius: AppRadius.button,
            border: Border.all(color: AppColors.contour),
          ),
          child: Row(
            mainAxisAlignment: MainAxisAlignment.center,
            children: [
              const SizedBox.square(dimension: 20, child: CustomPaint(painter: _GoogleMark())),
              AppSpacing.gapSm,
              Text(AppStrings.continueGoogle, style: Theme.of(context).textTheme.titleMedium),
            ],
          ),
        ),
      );
}

/// Google's four-colour "G".
class _GoogleMark extends CustomPainter {
  const _GoogleMark();

  static const _blue = Color(0xFF4285F4);
  static const _green = Color(0xFF34A853);
  static const _yellow = Color(0xFFFBBC05);
  static const _red = Color(0xFFEA4335);

  @override
  void paint(Canvas canvas, Size s) {
    final stroke = s.width * 0.2;
    final rect = Rect.fromLTWH(stroke / 2, stroke / 2, s.width - stroke, s.height - stroke);
    final p = Paint()
      ..style = PaintingStyle.stroke
      ..strokeWidth = stroke;
    void arc(Color c, double from, double sweep) => canvas.drawArc(rect, from, sweep, false, p..color = c);
    arc(_red, -2.6, 1.75);
    arc(_yellow, 2.6, 1.2);
    arc(_green, 0.75, 1.9);
    arc(_blue, -0.1, 0.9);
    canvas.drawRect(
      Rect.fromLTWH(s.width * 0.5, s.height * 0.5 - stroke / 2, s.width * 0.5, stroke),
      Paint()..color = _blue,
    );
  }

  @override
  bool shouldRepaint(_GoogleMark old) => false;
}

abstract final class Validators {
  static final _email = RegExp(r'^[^@\s]+@[^@\s]+\.[^@\s]+$');
  static final _password = RegExp(r'^(?=.*[A-Za-z])(?=.*\d).{8,}$');

  static String? email(String? v) => (v != null && _email.hasMatch(v.trim())) ? null : AppStrings.invalidEmail;
  static String? password(String? v) => (v != null && _password.hasMatch(v)) ? null : AppStrings.passwordRule;
  static String? notEmpty(String? v) => (v == null || v.trim().length < 2) ? AppStrings.required : null;
}
