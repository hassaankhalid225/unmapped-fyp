import 'package:flutter/material.dart';

import '../theme/app_colors.dart';
import 'motion.dart';

class PrimaryButton extends StatelessWidget {
  const PrimaryButton({
    super.key,
    required this.label,
    required this.onPressed,
    this.icon,
    this.accent = false,
    this.trailingIcon,
  });

  final String label;
  final VoidCallback? onPressed;
  final IconData? icon;
  final IconData? trailingIcon;

  /// Marigold variant for the main journey action on a screen.
  final bool accent;

  @override
  Widget build(BuildContext context) {
    final fg = accent ? AppColors.ink : AppColors.white;
    final child = Row(
      mainAxisSize: MainAxisSize.min,
      children: [
        if (icon != null) ...[Icon(icon, size: 20), const SizedBox(width: 8)],
        Text(label),
        if (trailingIcon != null) ...[const SizedBox(width: 10), Icon(trailingIcon, size: 22)],
      ],
    );
    final enabled = onPressed != null;
    return Pressable(
      onTap: enabled ? onPressed : null,
      child: IgnorePointer(
        child: FilledButton(
          style: FilledButton.styleFrom(
            backgroundColor: accent ? AppColors.marigold : AppColors.teal,
            foregroundColor: fg,
            disabledBackgroundColor: AppColors.contour,
            disabledForegroundColor: AppColors.muted,
          ),
          onPressed: enabled ? () {} : null,
          child: child,
        ),
      ),
    );
  }
}
