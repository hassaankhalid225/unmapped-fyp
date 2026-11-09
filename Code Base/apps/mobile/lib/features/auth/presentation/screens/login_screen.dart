import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../../../../core/constants/app_strings.dart';
import '../../../../core/router/route_names.dart';
import '../../../../core/theme/app_spacing.dart';
import '../../../../core/widgets/primary_button.dart';
import '../providers/auth_controller.dart';
import 'auth_form.dart';

class LoginScreen extends ConsumerStatefulWidget {
  const LoginScreen({super.key});

  @override
  ConsumerState<LoginScreen> createState() => _LoginScreenState();
}

class _LoginScreenState extends ConsumerState<LoginScreen> {
  final _form = GlobalKey<FormState>();
  final _email = TextEditingController();
  final _password = TextEditingController();
  bool _obscure = true;

  @override
  void dispose() {
    _email.dispose();
    _password.dispose();
    super.dispose();
  }

  void _submit() {
    if (!_form.currentState!.validate()) return;
    ref.read(authControllerProvider.notifier).login(_email.text.trim());
  }

  @override
  Widget build(BuildContext context) {
    return AuthScaffold(
      title: AppStrings.loginTitle,
      subtitle: AppStrings.loginBody,
      children: [
        Form(
          key: _form,
          child: Column(
            children: [
              TextFormField(
                controller: _email,
                keyboardType: TextInputType.emailAddress,
                autofillHints: const [AutofillHints.email],
                decoration: const InputDecoration(labelText: AppStrings.email),
                validator: Validators.email,
              ),
              AppSpacing.gapSm,
              TextFormField(
                controller: _password,
                obscureText: _obscure,
                autofillHints: const [AutofillHints.password],
                decoration: InputDecoration(
                  labelText: AppStrings.password,
                  suffixIcon: IconButton(
                    tooltip: _obscure ? AppStrings.showPassword : AppStrings.hidePassword,
                    icon: Icon(_obscure ? Icons.visibility_off : Icons.visibility),
                    onPressed: () => setState(() => _obscure = !_obscure),
                  ),
                ),
                validator: (v) => (v == null || v.isEmpty) ? AppStrings.required : null,
                onFieldSubmitted: (_) => _submit(),
              ),
            ],
          ),
        ),
        Align(
          alignment: Alignment.centerRight,
          child: TextButton(onPressed: () => context.push(Routes.forgot), child: const Text(AppStrings.forgotLink)),
        ),
        AppSpacing.gapXs,
        PrimaryButton(label: AppStrings.login, onPressed: _submit),
        AppSpacing.gapSm,
        const GoogleButton(),
        AppSpacing.gapSm,
        PrimaryButton(
          accent: true,
          label: AppStrings.continueGuest,
          onPressed: () => ref.read(authControllerProvider.notifier).continueAsGuest(),
        ),
        TextButton(onPressed: () => context.go(Routes.register), child: const Text(AppStrings.noAccount)),
      ],
    );
  }
}
