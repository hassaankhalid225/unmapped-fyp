import 'dart:convert';
import 'dart:io';

import 'package:flutter_test/flutter_test.dart';
import 'package:unmapped/core/constants/app_enums.dart';
import 'package:unmapped/core/constants/dummy_constants.dart';
import 'package:unmapped/core/dummy/dummy_data.dart';
import 'package:unmapped/features/trips/data/dummy_trip_builder.dart';
import 'package:unmapped/features/trips/data/trip_models.dart';

void main() {
  final data = DummyData(jsonDecode(File(DummyConstants.dataAsset).readAsStringSync()) as Map<String, dynamic>);
  final builder = DummyTripBuilder(data);
  final now = DateTime(2026, 11, 9);
  final request = TripRequest(
    regionSlug: data.regions.first['slug'] as String,
    startLat: 33.68,
    startLng: 73.04,
    startLabel: 'Islamabad',
    startDate: now,
    days: 3,
    pace: Pace.normal,
    interests: const {PlaceCategory.lake, PlaceCategory.waterfall},
    budget: BudgetBand.mid,
    vehicle: VehicleType.car,
  );

  test('a trip can be built for any destination and its stops resolve', () {
    final id = DummyData.customRegionId('Hunza Valley', 36.3167, 74.65);
    final custom = TripRequest(
      regionSlug: id,
      startLat: 33.68,
      startLng: 73.04,
      startLabel: 'Islamabad',
      startDate: now,
      days: 2,
      pace: Pace.normal,
      interests: const {PlaceCategory.viewpoint},
      budget: BudgetBand.mid,
      vehicle: VehicleType.car,
    );
    final trip = Trip.fromJson(builder.create(custom, id: 'y', now: now));
    expect(trip.title, startsWith('Hunza Valley'));
    expect(trip.allStops, isNotEmpty);
    for (final s in trip.allStops) {
      expect(data.place(s.place.id)['name'], s.place.name);
    }
  });

  test('every dummy place parses and has a photo', () {
    expect(data.places, isNotEmpty);
    expect(data.places.every((p) => (p['photos'] as List).isNotEmpty), isTrue);
  });

  test('builds a trip with no repeated stop and a matching budget', () {
    final trip = Trip.fromJson(builder.create(request, id: 'x', now: now));
    final ids = trip.allStops.map((s) => s.place.id).toList();
    expect(trip.itinerary, hasLength(3));
    expect(ids, isNotEmpty);
    expect(ids.toSet(), hasLength(ids.length));
    final b = trip.budget;
    expect(b.total, b.fuel + b.entry + b.food + b.stay);
  });

  test('re-route keeps locked stops and raises the version', () {
    final first = builder.create(request, id: 'x', now: now);
    final locked = Trip.fromJson(first).allStops.first.place.id;
    final next = Trip.fromJson(builder.reroute(first, RerouteRequest(locked: {locked}, stability: 0), now));
    expect(next.version, 2);
    expect(next.allStops.map((s) => s.place.id), contains(locked));
  });
}
