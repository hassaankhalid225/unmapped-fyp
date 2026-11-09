import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';

import '../../../../core/constants/app_strings.dart';
import '../../../../core/theme/app_colors.dart';
import '../../../../core/theme/app_motion.dart';
import '../../../../core/theme/app_spacing.dart';
import '../../../../core/widgets/controls.dart';
import '../../../../core/widgets/primary_button.dart';
import 'auth_form.dart';

/// One centred question, then a confirmation in the same place.
class ForgotPasswordScreen extends StatefulWidget {
  const ForgotPasswordScreen({super.key});

  @override
  State<ForgotPasswordScreen> createState() => _ForgotPasswordScreenState();
}

class _ForgotPasswordScreenState extends State<ForgotPasswordScreen> {
  static const _badge = 96.0;
  final _form = GlobalKey<FormState>();
  final _email = TextEditingController();
  bool _sent = false;

  @override
  void dispose() {
    _email.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final text = Theme.of(context).textTheme;
    return Scaffold(
      body: SafeArea(
        child: Padding(
          padding: const EdgeInsets.all(AppSpacing.xl),
          child: Column(
            children: [
              const Align(alignment: Alignment.centerLeft, child: RoundBackButton()),
              const Spacer(),
              AnimatedContainer(
                duration: AppMotion.base,
                width: _badge,
                height: _badge,
                decoration: BoxDecoration(color: _sent ? AppColors.marigold : AppColors.tealMist, shape: BoxShape.circle),
                child: Icon(
                  _sent ? Icons.mark_email_read_rounded : Icons.lock_reset_rounded,
                  size: _badge / 2,
                  color: _sent ? AppColors.ink : AppColors.teal,
                ),
              ),
              AppSpacing.gapLg,
              Text(_sent ? AppStrings.forgotSentTitle : AppStrings.forgotTitle, style: text.displayMedium),
              AppSpacing.gapXs,
              Text(
                _sent ? AppStrings.forgotSentBody(_email.text.trim()) : AppStrings.forgotBody,
                textAlign: TextAlign.center,
                style: text.bodyLarge?.copyWith(color: AppColors.muted),
              ),
              AppSpacing.gapXl,
              if (!_sent)
                Form(
                  key: _form,
                  child: TextFormField(
                    controller: _email,
                    keyboardType: TextInputType.emailAddress,
                    decoration: const InputDecoration(labelText: AppStrings.email),
                    validator: Validators.email,
                  ),
                ),
              const Spacer(flex: 2),
              SizedBox(
                width: double.infinity,
                child: PrimaryButton(
                  label: _sent ? AppStrings.backToLogin : AppStrings.sendLink,
                  onPressed: () {
                    if (_sent) return context.pop();
                    if (_form.currentState!.validate()) setState(() => _sent = true);
                  },
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }
}
