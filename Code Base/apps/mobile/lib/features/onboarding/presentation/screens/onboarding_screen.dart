import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../../../../core/constants/app_strings.dart';
import '../../../../core/router/route_names.dart';
import '../../../../core/storage/local_cache.dart';
import '../../../../core/theme/app_colors.dart';
import '../../../../core/theme/app_motion.dart';
import '../../../../core/theme/app_spacing.dart';
import '../../../../core/widgets/primary_button.dart';
import '../../../../core/widgets/valley_scene.dart';

class OnboardingScreen extends ConsumerStatefulWidget {
  const OnboardingScreen({super.key});

  @override
  ConsumerState<OnboardingScreen> createState() => _OnboardingScreenState();
}

class _OnboardingScreenState extends ConsumerState<OnboardingScreen> {
  static const _sceneShare = 0.58;
  static const _scenes = [SceneKind.peaks, SceneKind.waterfall, SceneKind.forest];

  final _controller = PageController();
  int _page = 0;

  Future<void> _finish() async {
    await ref.read(localCacheProvider).setOnboardingDone();
    if (mounted) context.go(Routes.login);
  }

  @override
  void dispose() {
    _controller.dispose();
    super.dispose();
  }

  double get _offset => _controller.hasClients ? (_controller.page ?? 0) : 0;

  @override
  Widget build(BuildContext context) {
    final count = AppStrings.onboardingTitles.length;
    final last = _page == count - 1;
    final text = Theme.of(context).textTheme;
    final sceneHeight = MediaQuery.sizeOf(context).height * _sceneShare;

    return Scaffold(
      body: Stack(
        children: [
          SizedBox(
            height: sceneHeight,
            width: double.infinity,
            child: AnimatedBuilder(
              animation: _controller,
              builder: (_, __) => AnimatedSwitcher(
                duration: AppMotion.page,
                child: ValleyScene(
                  key: ValueKey(_page),
                  kind: _scenes[_page],
                  scrim: SceneScrim.top,
                  ground: AppColors.snow,
                  shift: _offset - _page,
                ),
              ),
            ),
          ),
          PageView.builder(
            controller: _controller,
            itemCount: count,
            onPageChanged: (i) => setState(() => _page = i),
            itemBuilder: (_, i) => Padding(
              padding: EdgeInsets.fromLTRB(AppSpacing.xl, sceneHeight, AppSpacing.xl, 0),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(AppStrings.onboardingTitles[i], style: text.displayMedium),
                  AppSpacing.gapSm,
                  Text(AppStrings.onboardingBodies[i], style: text.bodyLarge?.copyWith(color: AppColors.muted)),
                ],
              ),
            ),
          ),
          SafeArea(
            child: Align(
              alignment: Alignment.topRight,
              child: TextButton(
                style: TextButton.styleFrom(foregroundColor: AppColors.white),
                onPressed: _finish,
                child: const Text(AppStrings.skip),
              ),
            ),
          ),
          Positioned(
            left: AppSpacing.xl,
            right: AppSpacing.xl,
            bottom: AppSpacing.xl,
            child: SafeArea(
              child: Row(
                children: [
                  for (var i = 0; i < count; i++)
                    AnimatedContainer(
                      duration: AppMotion.base,
                      curve: AppMotion.standard,
                      margin: const EdgeInsets.only(right: AppSpacing.xs - 2),
                      width: i == _page ? 26 : AppSpacing.xs,
                      height: AppSpacing.xs,
                      decoration: BoxDecoration(
                        color: i == _page ? AppColors.teal : AppColors.contour,
                        borderRadius: AppRadius.chip,
                      ),
                    ),
                  const Spacer(),
                  SizedBox(
                    width: 170,
                    child: PrimaryButton(
                      accent: true,
                      label: last ? AppStrings.getStarted : AppStrings.continueLabel,
                      onPressed: last
                          ? _finish
                          : () => _controller.nextPage(duration: AppMotion.page, curve: AppMotion.standard),
                    ),
                  ),
                ],
              ),
            ),
          ),
        ],
      ),
    );
  }
}
