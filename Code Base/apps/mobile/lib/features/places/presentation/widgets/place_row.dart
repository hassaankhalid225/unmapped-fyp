import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';

import '../../../../core/constants/app_strings.dart';
import '../../../../core/router/route_names.dart';
import '../../../../core/theme/app_colors.dart';
import '../../../../core/theme/app_spacing.dart';
import '../../../../core/utils/formatters.dart';
import '../../../../core/widgets/motion.dart';
import '../../../../core/widgets/place_image.dart';
import '../../../../shared/models/place.dart';

/// A place in a list: category tile, name and one line of context.
class PlaceRow extends StatelessWidget {
  const PlaceRow({super.key, required this.place});
  final PlaceSummary place;

  @override
  Widget build(BuildContext context) {
    final text = Theme.of(context).textTheme;
    final sure = AppStrings.sureOf(Fmt.percent(place.credibility));
    return Padding(
      padding: const EdgeInsets.only(bottom: AppSpacing.xs),
      child: Pressable(
        label: place.name,
        onTap: () => context.push(Routes.place(place.id)),
        child: Container(
          padding: const EdgeInsets.all(AppSpacing.sm),
          decoration: BoxDecoration(color: AppColors.white, borderRadius: AppRadius.card),
          child: Row(
            children: [
              ClipRRect(
                borderRadius: BorderRadius.circular(AppRadius.md),
                child: PlaceImage(
                  url: place.thumbnail,
                  category: place.category,
                  width: AppSizes.tileIcon,
                  height: AppSizes.tileIcon,
                ),
              ),
              AppSpacing.gapSm,
              Expanded(
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(place.name, style: text.titleMedium, maxLines: 1, overflow: TextOverflow.ellipsis),
                    Text('${place.category.label}, $sure', style: text.bodySmall),
                  ],
                ),
              ),
              const Icon(Icons.chevron_right_rounded, color: AppColors.muted),
            ],
          ),
        ),
      ),
    );
  }
}
