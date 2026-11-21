import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:go_router/go_router.dart';

import '../../../../core/constants/app_strings.dart';
import '../../../../core/router/route_names.dart';
import '../../../../core/theme/app_colors.dart';
import '../../../../core/theme/app_motion.dart';
import '../../../../core/theme/app_typography.dart';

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
      extendBody: false,
      body: FadeTransition(
        opacity: curved,
        child: widget.shell,
      ),
      bottomNavigationBar: _BottomNavBar(
        index: widget.shell.currentIndex,
        onTap: (i) => widget.shell.goBranch(i, initialLocation: i == widget.shell.currentIndex),
        onPlan: () => context.push(Routes.plan),
      ),
    );
  }
}

/// Home · Explore · [Plan a trip] · Trips · Profile. Saved places open from Profile.
class _BottomNavBar extends StatelessWidget {
  const _BottomNavBar({required this.index, required this.onTap, required this.onPlan});
  final int index;
  final ValueChanged<int> onTap;
  final VoidCallback onPlan;

  static const _barHeight = 64.0;
  static const _planSize = 62.0;
  static const _planLift = 24.0;

  // (branch index in app_router, active icon, inactive icon, label)
  static const _left = [
    (0, Icons.home_filled, Icons.home_outlined, 'Home'),
    (1, Icons.explore_rounded, Icons.explore_outlined, 'Explore'),
  ];
  static const _right = [
    (2, Icons.luggage_rounded, Icons.luggage_outlined, 'Trips'),
    (4, Icons.person_rounded, Icons.person_outline_rounded, 'Profile'),
  ];

  Widget _tab((int, IconData, IconData, String) item) {
    final (branch, active, inactive, label) = item;
    return Expanded(
      child: _NavTab(
        selected: branch == index,
        icon: branch == index ? active : inactive,
        label: label,
        onTap: () => onTap(branch),
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    final bottom = MediaQuery.paddingOf(context).bottom;
    return SizedBox(
      height: _barHeight + bottom + _planLift,
      child: Stack(
        clipBehavior: Clip.none,
        alignment: Alignment.topCenter,
        children: [
          Positioned.fill(
            top: _planLift,
            child: DecoratedBox(
              decoration: BoxDecoration(
                color: AppColors.white,
                borderRadius: const BorderRadius.vertical(top: Radius.circular(24)),
                boxShadow: [
                  BoxShadow(color: Colors.black.withValues(alpha: 0.07), blurRadius: 18, offset: const Offset(0, -4)),
                ],
              ),
              child: Padding(
                padding: EdgeInsets.only(bottom: bottom),
                child: Row(
                  crossAxisAlignment: CrossAxisAlignment.stretch,
                  children: [
                    ..._left.map(_tab),
                    // Room for the raised Plan button; its label sits on the bar under it.
                    SizedBox(
                      width: _planSize + 30,
                      child: Align(
                        alignment: const Alignment(0, 0.78),
                        child: Text(
                          AppStrings.planTrip,
                          maxLines: 1,
                          style: AppTypography.sans(size: 11, weight: FontWeight.w700, color: AppColors.forestGreen),
                        ),
                      ),
                    ),
                    ..._right.map(_tab),
                  ],
                ),
              ),
            ),
          ),
          Positioned(top: -14, child: _PlanButton(size: _planSize, onTap: onPlan)),
        ],
      ),
    );
  }
}

class _NavTab extends StatelessWidget {
  const _NavTab({required this.selected, required this.icon, required this.label, required this.onTap});
  final bool selected;
  final IconData icon;
  final String label;
  final VoidCallback onTap;

  @override
  Widget build(BuildContext context) {
    final color = selected ? AppColors.forestGreen : AppColors.muted;
    return Semantics(
      button: true,
      selected: selected,
      label: label,
      excludeSemantics: true,
      child: InkResponse(
        onTap: onTap,
        radius: 32,
        child: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            AnimatedScale(
              scale: selected ? 1.12 : 1,
              duration: AppMotion.base,
              curve: AppMotion.standard,
              child: Icon(icon, size: 24, color: color),
            ),
            const SizedBox(height: 3),
            Text(
              label,
              style: AppTypography.sans(size: 11, weight: selected ? FontWeight.w700 : FontWeight.w500, color: color),
            ),
            const SizedBox(height: 4),
            AnimatedContainer(
              duration: AppMotion.base,
              curve: AppMotion.standard,
              width: selected ? 18 : 0,
              height: 3,
              decoration: BoxDecoration(color: AppColors.forestGreen, borderRadius: BorderRadius.circular(2)),
            ),
          ],
        ),
      ),
    );
  }
}

/// The raised "Plan a trip" button. It breathes (grows, then shrinks back) with a soft halo
/// and dips when pressed. It stays still when the system asks for reduced motion.
class _PlanButton extends StatefulWidget {
  const _PlanButton({required this.size, required this.onTap});
  final double size;
  final VoidCallback onTap;

  @override
  State<_PlanButton> createState() => _PlanButtonState();
}

class _PlanButtonState extends State<_PlanButton> with SingleTickerProviderStateMixin {
  late final AnimationController _pulse = AnimationController(vsync: this, duration: AppMotion.loop);
  bool _pressed = false;

  @override
  void didChangeDependencies() {
    super.didChangeDependencies();
    if (MediaQuery.disableAnimationsOf(context)) {
      _pulse
        ..stop()
        ..value = 0;
    } else if (!_pulse.isAnimating) {
      _pulse.repeat();
    }
  }

  @override
  void dispose() {
    _pulse.dispose();
    super.dispose();
  }

  void _press(bool down) => setState(() => _pressed = down);

  @override
  Widget build(BuildContext context) {
    final s = widget.size;
    final box = s + 28;
    return Semantics(
      button: true,
      label: AppStrings.planTrip,
      excludeSemantics: true,
      child: GestureDetector(
        onTapDown: (_) => _press(true),
        onTapCancel: () => _press(false),
        onTapUp: (_) => _press(false),
        onTap: () {
          HapticFeedback.mediumImpact();
          widget.onTap();
        },
        child: AnimatedBuilder(
          animation: _pulse,
          builder: (context, child) {
            final t = _pulse.value;
            // 0 -> 1 -> 0 once per loop: the button grows, then settles back.
            final breath = Curves.easeInOut.transform(t < 0.5 ? t * 2 : (1 - t) * 2);
            final scale = (_pressed ? 0.9 : 1.0) * (1 + 0.08 * breath);
            final halo = s * (1 + 0.4 * t);
            return SizedBox(
              width: box,
              height: box,
              child: Stack(
                alignment: Alignment.center,
                children: [
                  // Halo ring that grows outward and fades away.
                  Container(
                    width: halo,
                    height: halo,
                    decoration: BoxDecoration(
                      shape: BoxShape.circle,
                      color: AppColors.tealSoft.withValues(alpha: 0.35 * (1 - t)),
                    ),
                  ),
                  Transform.scale(scale: scale, child: child),
                ],
              ),
            );
          },
          child: Container(
            width: s,
            height: s,
            decoration: BoxDecoration(
              shape: BoxShape.circle,
              gradient: const LinearGradient(
                begin: Alignment.topLeft,
                end: Alignment.bottomRight,
                colors: [AppColors.forestGreenLight, AppColors.forestGreenDark],
              ),
              border: Border.all(color: AppColors.white, width: 4),
              boxShadow: [
                BoxShadow(
                  color: AppColors.forestGreen.withValues(alpha: 0.35),
                  blurRadius: 16,
                  offset: const Offset(0, 6),
                ),
              ],
            ),
            child: const Icon(Icons.add_location_alt_rounded, color: AppColors.white, size: 28),
          ),
        ),
      ),
    );
  }
}
