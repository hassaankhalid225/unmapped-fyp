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
import '../../../../shared/models/place.dart';
import '../../../places/data/places_repository.dart';
import '../../data/user_data.dart';

/// A two-column masonry wall of photos of different heights.
class SavedPlacesScreen extends ConsumerWidget {
  const SavedPlacesScreen({super.key});

  static const _tall = 230.0;
  static const _short = 160.0;

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final text = Theme.of(context).textTheme;
    final ids = ref.watch(userDataProvider).ids(UserKeys.saved);
    final repo = ref.watch(placesRepositoryProvider);
    final places = ids.map(repo.detail).toList();

    Widget tile(PlaceSummary p, double height, int i) => Reveal(
          index: i,
          child: Padding(
            padding: const EdgeInsets.only(bottom: AppSpacing.sm),
            child: Pressable(
              label: p.name,
              onTap: () => context.push(Routes.place(p.id)),
              child: ClipRRect(
                borderRadius: AppRadius.card,
                child: SizedBox(
                  height: height,
                  child: Stack(
                    fit: StackFit.expand,
                    children: [
                      PlaceImage(url: p.thumbnail, category: p.category),
                      Positioned(
                        left: 0,
                        right: 0,
                        bottom: 0,
                        child: Container(
                          padding: const EdgeInsets.all(AppSpacing.xs),
                          color: AppColors.photoScrim,
                          child: Text(p.name, style: text.titleSmall?.copyWith(color: AppColors.white)),
                        ),
                      ),
                      Positioned(
                        top: 0,
                        right: 0,
                        child: IconButton(
                          tooltip: AppStrings.removeSaved,
                          icon: const Icon(Icons.favorite_rounded, color: AppColors.white),
                          onPressed: () => ref.read(userDataProvider.notifier).toggle(UserKeys.saved, p.id),
                        ),
                      ),
                    ],
                  ),
                ),
              ),
            ),
          ),
        );

    return Scaffold(
      body: SafeArea(
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Padding(
              padding: const EdgeInsets.all(AppSpacing.md),
              child: Row(
                children: [
                  const RoundBackButton(),
                  AppSpacing.gapSm,
                  Text(AppStrings.savedPlaces, style: text.headlineMedium),
                ],
              ),
            ),
            Expanded(
              child: places.isEmpty
                  ? const EmptyView(message: AppStrings.savedEmpty, icon: Icons.favorite_border_rounded)
                  : SingleChildScrollView(
                      padding: AppSpacing.screenPadding,
                      child: Row(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          Expanded(
                            child: Column(
                              children: [
                                for (var i = 0; i < places.length; i += 2)
                                  tile(places[i], i % 4 == 0 ? _tall : _short, i),
                              ],
                            ),
                          ),
                          AppSpacing.gapSm,
                          Expanded(
                            child: Column(
                              children: [
                                for (var i = 1; i < places.length; i += 2)
                                  tile(places[i], i % 4 == 1 ? _short : _tall, i),
                              ],
                            ),
                          ),
                        ],
                      ),
                    ),
            ),
          ],
        ),
      ),
    );
  }
}
