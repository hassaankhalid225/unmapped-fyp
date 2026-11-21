import '../../../core/constants/asset_paths.dart';
import '../../../shared/models/json.dart';
import '../../../shared/models/region.dart';

/// One highlight shown on the experience's "Itinerary" tab.
class TourStop {
  const TourStop({required this.title, this.time = '', this.description = '', this.isHidden = false});

  final String time;
  final String title;
  final String description;
  final bool isHidden;
}

class DayPlan {
  const DayPlan({required this.dayNumber, required this.title, required this.stops});

  final int dayNumber;
  final String title;
  final List<TourStop> stops;
}

/// A curated, bookable tour package from GET /experiences.
///
/// Presentation-only fields (the bundled hero photo, location label) are derived here
/// so the cards keep their look while the data comes from the API.
class ExperienceItem {
  const ExperienceItem({
    required this.id,
    required this.regionId,
    required this.slug,
    required this.title,
    required this.subtitle,
    required this.days,
    required this.pricePkr,
    required this.rating,
    required this.reviewsCount,
    required this.category,
    required this.heroAsset,
    required this.inclusions,
    required this.highlights,
    this.description,
    this.photoUrl,
    this.isRecommended = false,
    this.location = '',
    this.province = '',
  });

  final String id;
  final String regionId;
  final String slug;
  final String title;
  final String subtitle;
  final String? description;
  final int days;
  final int pricePkr;
  final double rating;
  final int reviewsCount;
  final String category;
  final String heroAsset;
  final String? photoUrl;
  final bool isRecommended;
  final String location;
  final String province;
  final List<String> inclusions;
  final List<String> highlights;

  int get nights => days > 1 ? days - 1 : 0;
  String get aboutText => description ?? subtitle;

  static const _hiddenWords = ['hidden', 'secret', 'unmapped'];
  static bool _soundsHidden(String s) => _hiddenWords.any(s.toLowerCase().contains);

  /// Packages that advertise verified hidden spots in their copy.
  bool get isHiddenGem => _soundsHidden('$title $subtitle ${highlights.join(' ')}');

  /// Highlights, shown as one list (the API does not split packages into days).
  List<DayPlan> get itineraryDays => highlights.isEmpty
      ? const []
      : [
          DayPlan(
            dayNumber: 1,
            title: '',
            stops: [for (final h in highlights) TourStop(title: h, isHidden: _soundsHidden(h))],
          ),
        ];

  /// Bundled scene photo that best matches the package (used when the API has no image).
  static String sceneFor(String text) {
    final t = text.toLowerCase();
    if (t.contains('lake')) return AssetPaths.sceneLake;
    if (t.contains('waterfall') || t.contains('spring')) return AssetPaths.sceneWaterfall;
    if (t.contains('murree')) return AssetPaths.sceneMurree;
    if (t.contains('gali') || t.contains('pine') || t.contains('forest')) return AssetPaths.sceneGaliyat;
    return AssetPaths.sceneKalam;
  }

  factory ExperienceItem.fromJson(Json j, {Region? region}) {
    final title = j.str('title');
    final subtitle = j.strOrNull('subtitle') ?? '';
    return ExperienceItem(
      id: j.str('id'),
      regionId: j.str('region_id'),
      slug: j.strOrNull('slug') ?? j.str('id'),
      title: title,
      subtitle: subtitle,
      description: j.strOrNull('description'),
      days: j.integer('duration_days', 1),
      pricePkr: j.integer('price_pkr'),
      rating: j.dbl('rating'),
      reviewsCount: j.integer('review_count'),
      category: j.strOrNull('category') ?? '',
      heroAsset: sceneFor('$title $subtitle ${region?.slug ?? ''}'),
      photoUrl: j.strOrNull('image_url'),
      isRecommended: j.boolean('is_featured'),
      inclusions: j.strings('inclusions'),
      highlights: j.strings('highlights'),
      location: region?.shortName ?? '',
      province: region?.name ?? '',
    );
  }
}
