import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../../../../core/constants/app_strings.dart';
import '../../../../core/network/api_exception.dart';
import '../../../../core/theme/app_colors.dart';
import '../../../../core/theme/app_spacing.dart';
import '../../../../core/widgets/controls.dart';
import '../../../../core/widgets/primary_button.dart';
import '../../../auth/presentation/providers/auth_controller.dart';
import '../../../auth/presentation/screens/auth_form.dart';

/// A teal band with the avatar sitting across its edge, form below.
class EditProfileScreen extends ConsumerStatefulWidget {
  const EditProfileScreen({super.key});

  @override
  ConsumerState<EditProfileScreen> createState() => _EditProfileScreenState();
}

class _EditProfileScreenState extends ConsumerState<EditProfileScreen> {
  static const _band = 150.0;
  static const _avatar = 52.0;
  final _form = GlobalKey<FormState>();
  late final _name = TextEditingController(text: ref.read(authControllerProvider).user?.fullName);
  late final _city = TextEditingController(text: ref.read(authControllerProvider).user?.homeCity);
  bool _busy = false;

  @override
  void dispose() {
    _name.dispose();
    _city.dispose();
    super.dispose();
  }

  /// PATCH /users/me.
  Future<void> _save() async {
    if (!_form.currentState!.validate()) return;
    setState(() => _busy = true);
    try {
      await ref
          .read(authControllerProvider.notifier)
          .updateProfile(fullName: _name.text.trim(), homeCity: _city.text.trim());
      if (!mounted) return;
      showSnack(context, AppStrings.profileSaved);
      context.pop();
    } on ApiException catch (e) {
      if (mounted) showSnack(context, e.message);
    } finally {
      if (mounted) setState(() => _busy = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    final text = Theme.of(context).textTheme;
    final user = ref.watch(authControllerProvider).user;
    final initial = (user?.fullName.isNotEmpty ?? false) ? user!.fullName[0].toUpperCase() : '';
    return Scaffold(
      body: ListView(
        padding: EdgeInsets.zero,
        children: [
          SizedBox(
            height: _band + _avatar,
            child: Stack(
              alignment: Alignment.bottomCenter,
              children: [
                const Positioned(top: 0, left: 0, right: 0, height: _band, child: ColoredBox(color: AppColors.teal)),
                Positioned(
                  top: MediaQuery.paddingOf(context).top + AppSpacing.sm,
                  left: AppSpacing.md,
                  child: const RoundBackButton(),
                ),
                CircleAvatar(
                  radius: _avatar,
                  backgroundColor: AppColors.snow,
                  child: CircleAvatar(
                    radius: _avatar - AppSpacing.xxs,
                    backgroundColor: AppColors.marigold,
                    backgroundImage: user?.avatarUrl == null ? null : NetworkImage(user!.avatarUrl!),
                    child: user?.avatarUrl == null ? Text(initial, style: text.displayMedium) : null,
                  ),
                ),
              ],
            ),
          ),
          Padding(
            padding: const EdgeInsets.all(AppSpacing.xl),
            child: Form(
              key: _form,
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.stretch,
                children: [
                  Text(user?.email ?? '', textAlign: TextAlign.center, style: text.bodyMedium?.copyWith(color: AppColors.muted)),
                  AppSpacing.gapLg,
                  TextFormField(
                    controller: _name,
                    textCapitalization: TextCapitalization.words,
                    decoration: const InputDecoration(labelText: AppStrings.fullName),
                    validator: Validators.notEmpty,
                  ),
                  AppSpacing.gapSm,
                  TextFormField(
                    controller: _city,
                    textCapitalization: TextCapitalization.words,
                    decoration: const InputDecoration(labelText: AppStrings.homeCity, hintText: AppStrings.homeCityHint),
                  ),
                  AppSpacing.gapXl,
                  PrimaryButton(label: AppStrings.save, loading: _busy, onPressed: _save),
                ],
              ),
            ),
          ),
        ],
      ),
    );
  }
}
