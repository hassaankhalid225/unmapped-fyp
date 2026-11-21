import 'dart:convert';
import 'dart:io';

import 'package:flutter_test/flutter_test.dart';
import 'package:unmapped/core/constants/app_enums.dart';
import 'package:unmapped/core/utils/formatters.dart';
import 'package:unmapped/features/trips/data/trip_models.dart';
import 'package:unmapped/features/places/data/place_models.dart';
import 'package:unmapped/shared/models/place.dart';
import 'package:unmapped/shared/models/user.dart';

Map<String, dynamic> fixture(String name) =>
    jsonDecode(File('test/fixtures/$name').readAsStringSync()) as Map<String, dynamic>;

void main() {
  group('Trip.fromJson (real API fixture)', () {
    final trip = Trip.fromJson(fixture('trip.json'));

    test('parses days and stops', () {
      expect(trip.days, 3);
      expect(trip.itinerary, hasLength(3));
      expect(trip.allStops, isNotEmpty);
      expect(trip.budget.total, greaterThan(0));
    });

    test('stops are chronological within a day', () {
      for (final d in trip.itinerary) {
        for (var i = 1; i < d.stops.length; i++) {
          expect(d.stops[i].arriveAt.isAfter(d.stops[i - 1].departAt) || d.stops[i].arriveAt == d.stops[i - 1].departAt, isTrue);
        }
      }
    });

    test('hidden count matches badges', () {
      expect(trip.allStops.where((s) => s.place.isHidden).length, trip.hiddenSpots);
    });
  });

  test('PlaceDetail.fromJson', () {
    final p = PlaceDetail.fromJson(fixture('place.json'));
    expect(p.name, isNotEmpty);
    expect(p.category, isA<PlaceCategory>());
    expect(p.accessDifficulty, inInclusiveRange(1, 5));
  });

  test('TripRequest serialises enums to API values', () {
    final json = TripRequest(
      regionSlug: 'swat-malam-jabba',
      startLat: 33.6,
      startLng: 73.0,
      startLabel: 'Islamabad',
      startDate: DateTime(2027, 6, 12),
      days: 3,
      pace: Pace.packed,
      interests: {PlaceCategory.lake},
      budget: BudgetBand.low,
      vehicle: VehicleType.suv4x4,
    ).toJson();
    expect(json['vehicle_type'], 'suv_4x4');
    expect(json['start_date'], '2027-06-12');
    expect(json['interests'], ['lake']);
  });

  test('formatters', () {
    expect(Fmt.duration(45 * 60), '45 min');
    expect(Fmt.duration(90 * 60), '1 h 30 min');
    expect(Fmt.distance(850), '850 m');
    expect(Fmt.distance(12500), '13 km');
    expect(Fmt.months([6, 7, 8, 9]), 'Jun – Sep');
    expect(Fmt.months([]), 'All year');
  });

  test('user preferences round-trip to API values', () {
    final u = AppUser.fromJson({
      'id': 'u1',
      'email': 'a@b.pk',
      'full_name': 'A',
      'role': 'traveller',
      'preferences': {'pace': 'relaxed', 'interests': <String>[], 'budget_band': 'high', 'vehicle_type': 'suv_4x4'},
    });
    expect(u.preferences.vehicle, VehicleType.suv4x4);
    expect(u.preferences.effectiveInterests, UserPreferences.defaultInterests);
    expect(u.preferences.toJson()['vehicle_type'], 'suv_4x4');
  });

  test('Region parses bbox for hazards', () {
    final r = Region.fromJson({
      'id': 'r1',
      'slug': 'swat-malam-jabba',
      'name': 'Swat & Malam Jabba',
      'center_lat': 34.85,
      'center_lng': 72.45,
      'bbox': [72.05, 34.55, 72.95, 35.85],
    });
    expect(r.shortName, 'Swat');
    expect(r.bboxParam, '72.05,34.55,72.95,35.85');
  });

  test('Trip reads reroute_suggested and warnings', () {
    final j = fixture('trip.json')..['reroute_suggested'] = true;
    final trip = Trip.fromJson(j);
    expect(trip.rerouteSuggested, isTrue);
    expect(trip.warnings, isEmpty);
  });

  test('submission stages and passport parse', () {
    expect(SpotSubmission.fromJson({'id': 's', 'name': 'n', 'status': 'in_review'}).stage, 1);
    final p = Passport.fromJson({
      'total_visits': 1,
      'hidden_spots_discovered': 1,
      'explorer_tier': 'Trailblazer',
      'visits': [
        {'id': 'v', 'place_id': 'p', 'place_name': 'Lake', 'category': 'lake', 'is_hidden': true, 'checked_in_at': '2026-11-20T10:00:00Z'},
      ],
    });
    expect(p.visits.single.category, PlaceCategory.lake);
  });
}
