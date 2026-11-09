import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';

import '../constants/app_strings.dart';
import '../theme/app_colors.dart';
import '../theme/app_motion.dart';
import '../theme/app_spacing.dart';
import 'motion.dart';

/// Rounded choice with an animated selected state.
class SelectPill extends StatelessWidget {
  const SelectPill({super.key, required this.label, required this.selected, required this.onTap, this.accent = false});
  final String label;
  final bool selected;
  final VoidCallback onTap;
  final bool accent;

  @override
  Widget build(BuildContext context) {
    final base = accent ? AppColors.marigold : AppColors.teal;
    final on = accent ? AppColors.ink : AppColors.white;
    return Pressable(
      onTap: onTap,
      label: label,
      child: AnimatedContainer(
        duration: AppMotion.base,
        curve: AppMotion.standard,
        height: AppSizes.pillHeight,
        padding: const EdgeInsets.symmetric(horizontal: AppSpacing.md),
        alignment: Alignment.center,
        decoration: BoxDecoration(color: selected ? base : AppColors.white, borderRadius: AppRadius.chip),
        child: Text(
          label,
          style: Theme.of(context).textTheme.labelMedium?.copyWith(color: selected ? on : AppColors.ink),
        ),
      ),
    );
  }
}

/// White circular back button that sits on scenes and maps.
class RoundBackButton extends StatelessWidget {
  const RoundBackButton({super.key});

  @override
  Widget build(BuildContext context) => RoundIconButton(
        icon: Icons.arrow_back_rounded,
        label: AppStrings.back,
        onTap: () => context.pop(),
      );
}

class RoundIconButton extends StatelessWidget {
  const RoundIconButton({super.key, required this.icon, required this.label, required this.onTap, this.color});
  final IconData icon;
  final String label;
  final VoidCallback? onTap;
  final Color? color;

  @override
  Widget build(BuildContext context) => Pressable(
        onTap: onTap,
        label: label,
        child: Container(
          width: AppSizes.roundButton,
          height: AppSizes.roundButton,
          decoration: const BoxDecoration(color: AppColors.white, shape: BoxShape.circle),
          child: Icon(icon, size: 21, color: color ?? AppColors.ink),
        ),
      );
}

/// White sheet that overlaps the scene or map above it.
BoxDecoration sheetDecoration() =>
    const BoxDecoration(color: AppColors.snow, borderRadius: AppRadius.sheet);

/// Small marigold or tinted tag.
class TagLabel extends StatelessWidget {
  const TagLabel({super.key, required this.text, this.color = AppColors.tealMist, this.ink = AppColors.tealDeep});
  final String text;
  final Color color;
  final Color ink;

  @override
  Widget build(BuildContext context) => Container(
        padding: const EdgeInsets.symmetric(horizontal: 9, vertical: AppSpacing.xxs),
        decoration: BoxDecoration(color: color, borderRadius: BorderRadius.circular(9)),
        child: Text(text, style: Theme.of(context).textTheme.labelSmall?.copyWith(color: ink)),
      );
}

/// Asks for a yes before something that cannot be undone.
Future<bool> confirmDestructive(
  BuildContext context, {
  required String title,
  required String body,
  required String action,
}) async =>
    await showDialog<bool>(
      context: context,
      builder: (c) => AlertDialog(
        title: Text(title),
        content: Text(body),
        actions: [
          TextButton(onPressed: () => Navigator.pop(c, false), child: const Text(AppStrings.cancel)),
          TextButton(
            style: TextButton.styleFrom(foregroundColor: AppColors.dangerText),
            onPressed: () => Navigator.pop(c, true),
            child: Text(action),
          ),
        ],
      ),
    ) ??
    false;

void showSnack(BuildContext context, String message) =>
    ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text(message)));
