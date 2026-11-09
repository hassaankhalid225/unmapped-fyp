import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';

import '../../../../core/constants/app_strings.dart';
import '../../../../core/theme/app_colors.dart';
import '../../../../core/theme/app_motion.dart';
import '../../../../core/theme/app_spacing.dart';
import '../../../../core/widgets/motion.dart';

class HomeShell extends StatefulWidget {
  const HomeShell({super.key, required this.shell});
  final StatefulNavigationShell shell;

  @override
  State<HomeShell> createState() => _HomeShellState();
}

class _HomeShellState extends State<HomeShell> with SingleTickerProviderStateMixin {
  late final AnimationController _fade = AnimationController(vsync: this, duration: AppMotion.page, value: 1);

  @override
  void didUpdateWidget(HomeShell old) {
    super.didUpdateWidget(old);
    if (old.shell.currentIndex != widget.shell.currentIndex && !MediaQuery.disableAnimationsOf(context)) {
      _fade.forward(from: 0);
    }
  }

  @override
  void dispose() {
    _fade.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final curved = CurvedAnimation(parent: _fade, curve: AppMotion.standard);
    return Scaffold(
      extendBody: true,
      body: FadeTransition(
        opacity: curved,
        child: SlideTransition(
          position: Tween(begin: const Offset(0, 0.015), end: Offset.zero).animate(curved),
          child: widget.shell,
        ),
      ),
      bottomNavigationBar: SafeArea(
        minimum: const EdgeInsets.fromLTRB(AppSpacing.lg, 0, AppSpacing.lg, AppSpacing.md - 2),
        child: _FloatingNav(
          index: widget.shell.currentIndex,
          onTap: (i) => widget.shell.goBranch(i, initialLocation: i == widget.shell.currentIndex),
        ),
      ),
    );
  }
}

class _FloatingNav extends StatelessWidget {
  const _FloatingNav({required this.index, required this.onTap});
  final int index;
  final ValueChanged<int> onTap;

  static const _tabs = [
    (Icons.explore_rounded, AppStrings.tabExplore),
    (Icons.map_rounded, AppStrings.tabTrips),
    (Icons.person_rounded, AppStrings.tabProfile),
  ];
  static const _inset = 7.0;

  @override
  Widget build(BuildContext context) {
    final label = Theme.of(context).textTheme.labelMedium?.copyWith(color: AppColors.white);
    return Container(
      height: AppSizes.navHeight,
      padding: const EdgeInsets.all(_inset),
      decoration: BoxDecoration(color: AppColors.ink, borderRadius: AppRadius.chip),
      child: Stack(
        fit: StackFit.expand,
        children: [
          AnimatedAlign(
            duration: AppMotion.page,
            curve: AppMotion.standard,
            alignment: Alignment(-1.0 + index.toDouble(), 0),
            child: FractionallySizedBox(
              widthFactor: 1 / _tabs.length,
              heightFactor: 1,
              child: DecoratedBox(
                decoration: BoxDecoration(color: AppColors.teal, borderRadius: AppRadius.chip),
              ),
            ),
          ),
          Row(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              for (final (i, (icon, text)) in _tabs.indexed)
                Expanded(
                  child: Pressable(
                    onTap: () => onTap(i),
                    label: text,
                    child: Row(
                      mainAxisAlignment: MainAxisAlignment.center,
                      children: [
                        Icon(icon, size: 19, color: AppColors.white),
                        const SizedBox(width: 6),
                        Text(text, style: label),
                      ],
                    ),
                  ),
                ),
            ],
          ),
        ],
      ),
    );
  }
}
