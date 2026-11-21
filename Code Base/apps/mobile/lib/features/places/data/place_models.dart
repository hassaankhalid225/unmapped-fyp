import '../../../core/constants/app_enums.dart';
import '../../../shared/models/json.dart';

/// Whether a write reached the server or is waiting in the offline sync queue.
enum WriteResult { sent, queued }

/// A review from GET /places/{id}/reviews (or one written offline and not yet synced).
class PlaceReview {
  const PlaceReview({
    required this.id,
    required this.placeId,
    required this.rating,
    this.body,
    this.createdAt,
    this.authorName,
    this.pending = false,
  });

  final String id;
  final String placeId;
  final int rating;
  final String? body;
  final DateTime? createdAt;
  final String? authorName;

  /// Written offline; shown to its author until the sync queue sends it.
  final bool pending;

  factory PlaceReview.fromJson(Json j) => PlaceReview(
        id: j.str('id'),
        placeId: j.str('place_id'),
        rating: j.integer('rating'),
        body: j.strOrNull('body'),
        createdAt: j.dateOrNull('created_at'),
        authorName: j.strOrNull('author_name') ?? j.strOrNull('user_name') ?? j.strOrNull('full_name'),
      );
}

/// A hidden spot the traveller sent for checking (CandidateOut).
class SpotSubmission {
  const SpotSubmission({required this.id, required this.name, required this.status, this.regionId, this.description, this.createdAt});
  final String id;
  final String name;
  final String status;
  final String? regionId;
  final String? description;
  final DateTime? createdAt;

  /// 0 = sent, 1 = being checked, 2 = live (approved/merged). -1 = rejected.
  int get stage => switch (status) {
        'new' => 0,
        'in_review' => 1,
        'approved' || 'merged' => 2,
        _ => -1,
      };

  factory SpotSubmission.fromJson(Json j) => SpotSubmission(
        id: j.str('id'),
        name: j.str('name'),
        status: j.str('status'),
        regionId: j.strOrNull('region_id'),
        description: j.strOrNull('description'),
        createdAt: j.dateOrNull('created_at'),
      );
}

/// One stamp in the explorer passport.
class Visit {
  const Visit({
    required this.id,
    required this.placeId,
    required this.placeName,
    required this.category,
    required this.isHidden,
    required this.checkedInAt,
  });

  final String id;
  final String placeId;
  final String placeName;
  final PlaceCategory category;
  final bool isHidden;
  final DateTime checkedInAt;

  factory Visit.fromJson(Json j) => Visit(
        id: j.str('id'),
        placeId: j.str('place_id'),
        placeName: j.str('place_name'),
        category: PlaceCategory.parse(j.str('category')),
        isHidden: j.boolean('is_hidden'),
        checkedInAt: j.date('checked_in_at'),
      );
}

/// GET /users/me/checkins.
class Passport {
  const Passport({required this.totalVisits, required this.hiddenSpots, required this.tier, required this.visits});
  final int totalVisits;
  final int hiddenSpots;
  final String tier;
  final List<Visit> visits;

  static const empty = Passport(totalVisits: 0, hiddenSpots: 0, tier: '', visits: []);

  factory Passport.fromJson(Json j) => Passport(
        totalVisits: j.integer('total_visits'),
        hiddenSpots: j.integer('hidden_spots_discovered'),
        tier: j.strOrNull('explorer_tier') ?? '',
        visits: j.list('visits', Visit.fromJson),
      );
}
