import 'package:latlong2/latlong.dart';

import '../../core/constants/app_enums.dart';
import 'json.dart';

class PlaceSummary {
  const PlaceSummary({
    required this.id,
    required this.name,
    required this.category,
    required this.lat,
    required this.lng,
    required this.isHidden,
    required this.credibility,
    required this.safetyTier,
    this.nameUr,
    this.thumbnail,
  });

  final String id;
  final String name;
  final String? nameUr;
  final PlaceCategory category;
  final double lat;
  final double lng;
  final bool isHidden;
  final double credibility;
  final String safetyTier;
  final String? thumbnail;

  LatLng get latLng => LatLng(lat, lng);

  factory PlaceSummary.fromJson(Json j) => PlaceSummary(
        id: j.str('id'),
        name: j.str('name'),
        nameUr: j.strOrNull('name_ur'),
        category: PlaceCategory.parse(j.str('category')),
        lat: j.dbl('lat'),
        lng: j.dbl('lng'),
        isHidden: j.boolean('is_hidden'),
        credibility: j.dbl('credibility'),
        safetyTier: j.str('safety_tier'),
        thumbnail: j.strOrNull('thumbnail'),
      );
}

class PlaceDetail extends PlaceSummary {
  const PlaceDetail({
    required super.id,
    required super.name,
    required super.category,
    required super.lat,
    required super.lng,
    required super.isHidden,
    required super.credibility,
    required super.safetyTier,
    super.nameUr,
    super.thumbnail,
    this.description,
    required this.accessDifficulty,
    required this.bestMonths,
    required this.visitDurationMin,
    required this.entryFeePkr,
    required this.photos,
    this.photoCredit,
    this.ratingAvg,
    required this.ratingCount,
  });

  final String? description;
  final int accessDifficulty;
  final List<int> bestMonths;
  final int visitDurationMin;
  final int entryFeePkr;
  final List<String> photos;

  /// Credit for the first photo, shown wherever that photo is shown.
  final String? photoCredit;
  final double? ratingAvg;
  final int ratingCount;

  factory PlaceDetail.fromJson(Json j) {
    final s = PlaceSummary.fromJson(j);
    return PlaceDetail(
      id: s.id,
      name: s.name,
      nameUr: s.nameUr,
      category: s.category,
      lat: s.lat,
      lng: s.lng,
      isHidden: s.isHidden,
      credibility: s.credibility,
      safetyTier: s.safetyTier,
      thumbnail: s.thumbnail,
      description: j.strOrNull('description'),
      accessDifficulty: j.integer('access_difficulty', 1),
      bestMonths: ((j['best_months'] as List<dynamic>?) ?? const []).cast<num>().map((e) => e.toInt()).toList(),
      visitDurationMin: j.integer('visit_duration_min', 45),
      entryFeePkr: j.integer('entry_fee_pkr'),
      photos: j.list('photos', (p) => p.str('url')),
      photoCredit: j.list('photos', (p) => p.strOrNull('attribution')).firstOrNull,
      ratingAvg: j.dblOrNull('rating_avg'),
      ratingCount: j.integer('rating_count'),
    );
  }
}
