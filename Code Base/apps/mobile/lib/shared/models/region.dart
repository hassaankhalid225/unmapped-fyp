import 'json.dart';

/// GET /regions. The planner only builds trips for these.
class Region {
  const Region({
    required this.id,
    required this.slug,
    required this.name,
    required this.centerLat,
    required this.centerLng,
    this.bbox,
  });

  final String id;
  final String slug;
  final String name;
  final double centerLat;
  final double centerLng;

  /// min_lng, min_lat, max_lng, max_lat.
  final List<double>? bbox;

  static const _nameSeparator = ' & ';

  /// "Swat & Malam Jabba" → "Swat".
  String get shortName => name.split(_nameSeparator).first;

  /// "Swat & Malam Jabba" → "Malam Jabba"; null when the name has one part.
  String? get subName => name.contains(_nameSeparator) ? name.split(_nameSeparator).last : null;

  /// "minLng,minLat,maxLng,maxLat" for /hazards/active.
  String? get bboxParam => bbox?.join(',');

  factory Region.fromJson(Json j) => Region(
        id: j.str('id'),
        slug: j.str('slug'),
        name: j.str('name'),
        centerLat: j.dbl('center_lat'),
        centerLng: j.dbl('center_lng'),
        bbox: (j['bbox'] as List<dynamic>?)?.cast<num>().map((e) => e.toDouble()).toList(),
      );
}
