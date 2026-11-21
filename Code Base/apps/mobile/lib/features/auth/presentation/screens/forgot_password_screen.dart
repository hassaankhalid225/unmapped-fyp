import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../../../../core/constants/app_strings.dart';
import '../../../../core/network/api_exception.dart';
import '../../../../core/theme/app_colors.dart';
import '../../../../core/theme/app_motion.dart';
import '../../../../core/theme/app_spacing.dart';
import '../../../../core/widgets/controls.dart';
import '../../../../core/widgets/primary_button.dart';
import '../providers/auth_controller.dart';
import 'auth_form.dart';

enum _Step { email, code, done }

/// Ask for the email, then the emailed code and a new password, then confirm.
class ForgotPasswordScreen extends ConsumerStatefulWidget {
  const ForgotPasswordScreen({super.key});

  @override
  ConsumerState<ForgotPasswordScreen> createState() => _ForgotPasswordScreenState();
}

class _ForgotPasswordScreenState extends ConsumerState<ForgotPasswordScreen> {
  static const _badge = 96.0;
  final _form = GlobalKey<FormState>();
  final _email = TextEditingController();
  final _code = TextEditingController();
  final _password = TextEditingController();
  _Step _step = _Step.email;
  bool _busy = false;

  @override
  void dispose() {
    _email.dispose();
    _code.dispose();
    _password.dispose();
    super.dispose();
  }

  AuthController get _auth => ref.read(authControllerProvider.notifier);

  Future<void> _next() async {
    if (_step == _Step.done) return context.pop();
    if (!_form.currentState!.validate()) return;
    setState(() => _busy = true);
    try {
      if (_step == _Step.email) {
        final res = await _auth.forgotPassword(_email.text.trim());
        // A local backend without SMTP returns the code directly (never in production).
        if (res.devToken != null) _code.text = res.devToken!;
        setState(() => _step = _Step.code);
      } else {
        await _auth.resetPassword(_code.text.trim(), _password.text);
        setState(() => _step = _Step.done);
      }
    } on ApiException catch (e) {
      if (mounted) showSnack(context, e.message);
    } finally {
      if (mounted) setState(() => _busy = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    final text = Theme.of(context).textTheme;
    final done = _step == _Step.done;
    final (title, body, button) = switch (_step) {
      _Step.email => (AppStrings.forgotTitle, AppStrings.forgotBody, AppStrings.sendLink),
      _Step.code => (AppStrings.forgotSentTitle, AppStrings.forgotSentBody(_email.text.trim()), AppStrings.resetPassword),
      _Step.done => (AppStrings.passwordResetTitle, AppStrings.passwordResetBody, AppStrings.backToLogin),
    };
    return Scaffold(
      body: SafeArea(
        child: SingleChildScrollView(
          padding: const EdgeInsets.all(AppSpacing.xl),
          child: Column(
            children: [
              const Align(alignment: Alignment.centerLeft, child: RoundBackButton()),
              AppSpacing.gapXl,
              AnimatedContainer(
                duration: AppMotion.base,
                width: _badge,
                height: _badge,
                decoration: BoxDecoration(
                  color: _step == _Step.email ? AppColors.tealMist : AppColors.marigold,
                  shape: BoxShape.circle,
                ),
                child: Icon(
                  done ? Icons.verified_user_rounded : (_step == _Step.code ? Icons.mark_email_read_rounded : Icons.lock_reset_rounded),
                  size: _badge / 2,
                  color: _step == _Step.email ? AppColors.teal : AppColors.ink,
                ),
              ),
              AppSpacing.gapLg,
              Text(title, style: text.displayMedium, textAlign: TextAlign.center),
              AppSpacing.gapXs,
              Text(body, textAlign: TextAlign.center, style: text.bodyLarge?.copyWith(color: AppColors.muted)),
              AppSpacing.gapXl,
              Form(
                key: _form,
                child: Column(
                  children: [
                    if (_step == _Step.email)
                      TextFormField(
                        controller: _email,
                        keyboardType: TextInputType.emailAddress,
                        decoration: const InputDecoration(labelText: AppStrings.email),
                        validator: Validators.email,
                      ),
                    if (_step == _Step.code) ...[
                      TextFormField(
                        controller: _code,
                        decoration: const InputDecoration(labelText: AppStrings.resetCode),
                        validator: Validators.notEmpty,
                      ),
                      AppSpacing.gapSm,
                      TextFormField(
                        controller: _password,
                        obscureText: true,
                        decoration: const InputDecoration(labelText: AppStrings.newPassword, helperText: AppStrings.passwordRule),
                        validator: Validators.password,
                      ),
                    ],
                  ],
                ),
              ),
              AppSpacing.gapXl,
              SizedBox(width: double.infinity, child: PrimaryButton(label: button, loading: _busy, onPressed: _next)),
            ],
          ),
        ),
      ),
    );
  }
}
