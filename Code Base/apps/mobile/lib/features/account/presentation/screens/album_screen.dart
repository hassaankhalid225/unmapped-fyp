import 'dart:math' as math;

import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../../../../core/constants/app_strings.dart';
import '../../../../core/router/route_names.dart';
import '../../../../core/theme/app_colors.dart';
import '../../../../core/theme/app_spacing.dart';
import '../../../../core/widgets/controls.dart';
import '../../../../core/widgets/motion.dart';
import '../../../../core/widgets/place_image.dart';
import '../../../../core/widgets/state_views.dart';
import '../../../places/data/places_repository.dart';
import '../../data/user_data.dart';

/// Instant-film prints scattered down a dark page.
class AlbumScreen extends ConsumerWidget {
  const AlbumScreen({super.key});

  static const _photo = 240.0;
  static const _tilt = 0.05;

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final text = Theme.of(context).textTheme;
    final repo = ref.watch(placesRepositoryProvider);
    final places = ref.watch(userDataProvider).ids(UserKeys.visited).map(repo.detail).toList();

    return Scaffold(
      backgroundColor: AppColors.ink,
      body: SafeArea(
        child: ListView(
          padding: const EdgeInsets.all(AppSpacing.lg),
          children: [
            const Align(alignment: Alignment.centerLeft, child: RoundBackButton()),
            AppSpacing.gapMd,
            Text(AppStrings.album, style: text.displayMedium?.copyWith(color: AppColors.white)),
            Text(AppStrings.albumBody, style: text.bodyLarge?.copyWith(color: AppColors.white)),
            AppSpacing.gapXl,
            if (places.isEmpty)
              const ColoredBox(
                color: AppColors.snow,
                child: EmptyView(message: AppStrings.albumEmpty, icon: Icons.photo_library_outlined),
              ),
            for (final (i, p) in places.indexed)
              Reveal(
                index: i,
                child: Align(
                  alignment: i.isEven ? Alignment.centerLeft : Alignment.centerRight,
                  child: Transform.rotate(
                    angle: math.cos(i * 1.7) * _tilt,
                    child: Pressable(
                      label: p.name,
                      onTap: () => context.push(Routes.place(p.id)),
                      child: Container(
                        width: _photo + AppSpacing.xl,
                        margin: const EdgeInsets.only(bottom: AppSpacing.lg),
                        padding: const EdgeInsets.fromLTRB(AppSpacing.sm, AppSpacing.sm, AppSpacing.sm, AppSpacing.lg),
                        color: AppColors.white,
                        child: Column(
                          children: [
                            PlaceImage(url: p.thumbnail, category: p.category, height: _photo, width: _photo),
                            AppSpacing.gapSm,
                            Text(p.name, style: text.titleMedium, textAlign: TextAlign.center),
                          ],
                        ),
                      ),
                    ),
                  ),
                ),
              ),
          ],
        ),
      ),
    );
  }
}
