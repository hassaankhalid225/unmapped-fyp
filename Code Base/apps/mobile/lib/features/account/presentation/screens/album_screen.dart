import 'dart:math' as math;

import 'package:cached_network_image/cached_network_image.dart';
import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../../../core/constants/app_strings.dart';
import '../../../../core/network/api_exception.dart';
import '../../../../core/theme/app_colors.dart';
import '../../../../core/theme/app_spacing.dart';
import '../../../../core/widgets/controls.dart';
import '../../../../core/widgets/motion.dart';
import '../../../../core/widgets/state_views.dart';
import '../../../trips/data/social_repository.dart';
import '../../../trips/presentation/providers/trips_providers.dart';
import '../../../../core/theme/app_overlay.dart';

/// Instant-film prints scattered down a dark page.
/// With [tripId] it is that trip's shared album (add/remove photos); without, every trip's photos.
class AlbumScreen extends ConsumerWidget {
  const AlbumScreen({super.key, this.tripId});
  final String? tripId;

  static const _photo = 240.0;
  static const _tilt = 0.05;

  Future<void> _add(BuildContext context, WidgetRef ref, String tripId) async {
    final url = TextEditingController();
    final caption = TextEditingController();
    final ok = await showDialog<bool>(
      context: context,
      builder: (c) => AlertDialog(
        title: const Text(AppStrings.addPhoto),
        content: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            TextField(
              controller: url,
              keyboardType: TextInputType.url,
              decoration: const InputDecoration(labelText: AppStrings.photoLink, hintText: AppStrings.photoLinkHint),
            ),
            TextField(controller: caption, decoration: const InputDecoration(labelText: AppStrings.caption)),
          ],
        ),
        actions: [
          TextButton(onPressed: () => Navigator.pop(c, false), child: const Text(AppStrings.cancel)),
          TextButton(onPressed: () => Navigator.pop(c, true), child: const Text(AppStrings.save)),
        ],
      ),
    );
    final link = url.text.trim();
    final note = caption.text.trim();
    url.dispose();
    caption.dispose();
    if (ok != true || Uri.tryParse(link)?.hasScheme != true) return;
    try {
      await ref.read(socialRepositoryProvider).addPhoto(tripId, imageUrl: link, caption: note);
      ref.invalidate(tripPhotosProvider(tripId));
    } on ApiException catch (e) {
      if (context.mounted) showSnack(context, e.message);
    }
  }

  Future<void> _remove(BuildContext context, WidgetRef ref, TripPhoto p) async {
    try {
      await ref.read(socialRepositoryProvider).deletePhoto(p.tripId, p.id);
      ref.invalidate(tripPhotosProvider(p.tripId));
      ref.invalidate(allTripPhotosProvider);
    } on ApiException catch (e) {
      if (context.mounted) showSnack(context, e.message);
    }
  }

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final text = Theme.of(context).textTheme;
    final id = tripId;
    final photos = id == null ? ref.watch(allTripPhotosProvider) : ref.watch(tripPhotosProvider(id));

    return LightStatusBar(
        child: Scaffold(
      backgroundColor: AppColors.ink,
      floatingActionButton: id == null
          ? null
          : FloatingActionButton.extended(
              backgroundColor: AppColors.marigold,
              foregroundColor: AppColors.ink,
              onPressed: () => _add(context, ref, id),
              icon: const Icon(Icons.add_a_photo_rounded),
              label: const Text(AppStrings.addPhoto),
            ),
      body: SafeArea(
        child: ListView(
          padding: const EdgeInsets.all(AppSpacing.lg),
          children: [
            const Align(alignment: Alignment.centerLeft, child: RoundBackButton()),
            AppSpacing.gapMd,
            Text(AppStrings.album, style: text.displayMedium?.copyWith(color: AppColors.white)),
            Text(AppStrings.albumBody, style: text.bodyLarge?.copyWith(color: AppColors.white)),
            AppSpacing.gapXl,
            ColoredBox(
              color: AppColors.ink,
              child: AsyncValueView(
                value: photos,
                onRetry: () =>
                    id == null ? ref.invalidate(allTripPhotosProvider) : ref.invalidate(tripPhotosProvider(id)),
                data: (list) => list.isEmpty
                    ? const ColoredBox(
                        color: AppColors.snow,
                        child: EmptyView(message: AppStrings.albumEmpty, icon: Icons.photo_library_outlined),
                      )
                    : Column(
                        children: [
                          for (final (i, p) in list.indexed)
                            Reveal(
                              index: i,
                              child: Align(
                                alignment: i.isEven ? Alignment.centerLeft : Alignment.centerRight,
                                child: Transform.rotate(
                                  angle: math.cos(i * 1.7) * _tilt,
                                  child: GestureDetector(
                                    onLongPress: id == null ? null : () => _remove(context, ref, p),
                                    child: Container(
                                      width: _photo + AppSpacing.xl,
                                      margin: const EdgeInsets.only(bottom: AppSpacing.lg),
                                      padding: const EdgeInsets.fromLTRB(
                                        AppSpacing.sm,
                                        AppSpacing.sm,
                                        AppSpacing.sm,
                                        AppSpacing.lg,
                                      ),
                                      color: AppColors.white,
                                      child: Column(
                                        children: [
                                          CachedNetworkImage(
                                            imageUrl: p.imageUrl,
                                            height: _photo,
                                            width: _photo,
                                            fit: BoxFit.cover,
                                            memCacheWidth: (_photo * 2).toInt(),
                                            errorWidget: (_, __, ___) => const SizedBox.square(
                                              dimension: _photo,
                                              child: Icon(Icons.broken_image_outlined, color: AppColors.muted),
                                            ),
                                          ),
                                          if (p.caption != null) ...[
                                            AppSpacing.gapSm,
                                            Text(p.caption!, style: text.titleMedium, textAlign: TextAlign.center),
                                          ],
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
            ),
          ],
        ),
      ),
    ));
  }
}
