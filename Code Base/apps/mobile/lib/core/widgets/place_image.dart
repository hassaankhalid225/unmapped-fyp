import 'package:cached_network_image/cached_network_image.dart';
import 'package:flutter/material.dart';

import '../constants/app_constants.dart';
import '../constants/app_enums.dart';
import '../theme/app_colors.dart';
import 'skeleton.dart';

/// Network photo; a skeleton while it loads, the category icon when there is none.
class PlaceImage extends StatelessWidget {
  const PlaceImage({super.key, required this.url, required this.category, this.height, this.width});
  final String? url;
  final PlaceCategory category;
  final double? height;
  final double? width;

  static const _memCacheWidth = 960;

  static IconData iconFor(PlaceCategory c) => switch (c) {
        PlaceCategory.viewpoint => Icons.landscape_rounded,
        PlaceCategory.lake => Icons.water_rounded,
        PlaceCategory.waterfall => Icons.water_drop_rounded,
        PlaceCategory.meadow => Icons.grass_rounded,
        PlaceCategory.trail => Icons.hiking_rounded,
        PlaceCategory.heritage => Icons.account_balance_rounded,
        PlaceCategory.religious => Icons.mosque_rounded,
        PlaceCategory.food => Icons.restaurant_rounded,
        PlaceCategory.market => Icons.storefront_rounded,
        PlaceCategory.park => Icons.park_rounded,
        PlaceCategory.adventure => Icons.paragliding_rounded,
        PlaceCategory.other => Icons.place_rounded,
      };

  @override
  Widget build(BuildContext context) {
    final placeholder = Container(
      height: height,
      width: width,
      color: AppColors.tealMist,
      alignment: Alignment.center,
      child: Icon(iconFor(category), color: AppColors.teal),
    );
    if (url == null) return placeholder;
    return CachedNetworkImage(
      imageUrl: url!,
      httpHeaders: const {'User-Agent': AppConstants.mapUserAgent},
      height: height,
      width: width,
      fit: BoxFit.cover,
      memCacheWidth: _memCacheWidth,
      placeholder: (_, __) => Skeleton(height: height, width: width),
      errorWidget: (_, __, ___) => placeholder,
    );
  }
}
