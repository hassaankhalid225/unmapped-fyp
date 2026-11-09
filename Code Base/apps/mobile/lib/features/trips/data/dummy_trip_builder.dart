import 'dart:math' as math;

import 'package:latlong2/latlong.dart';

import '../../../core/constants/app_enums.dart';
import '../../../core/constants/app_strings.dart';
import '../../../core/constants/dummy_constants.dart';
import '../../../core/dummy/dummy_data.dart';
import '../../../shared/models/json.dart';
import 'trip_models.dart';

/// Makes trips from the dummy places, in the same JSON shape the API returns.
/// A stand-in for the real planner until the app is attached to the backend.
class DummyTripBuilder {
  const DummyTripBuilder(this._data);
  final DummyData _data;

  static const _distance = Distance();
  static const _metersPerKm = 1000.0;
  static const _secondsPerHour = 3600.0;

  Json create(TripRequest req, {required String id, required DateTime now}) {
    final wanted = req.interests.map((e) => e.name).toSet();
    int score(Json p) => (wanted.contains(p.str('category')) ? 2 : 0) + (p.boolean('is_hidden') ? 1 : 0);
    final ranked = _data.placesIn(req.regionSlug)
      ..sort((a, b) {
        final byScore = score(b).compareTo(score(a));
        return byScore != 0 ? byScore : b.dbl('popularity').compareTo(a.dbl('popularity'));
      });

    final perDay = math.min(DummyConstants.stopsPerDay[req.pace]!, (ranked.length / req.days).ceil());
    final start = LatLng(req.startLat, req.startLng);
    final route = _nearestFirst(ranked.take(perDay * req.days).toList(), start);
    final startDate = DateTime(req.startDate.year, req.startDate.month, req.startDate.day);

    final region = Region.fromJson(_data.region(req.regionSlug));
    final base = <String, dynamic>{
      'id': id,
      'title': '${region.shortName}, ${AppStrings.dayCount(req.days)}',
      'start_label': req.startLabel,
      'start': <String, dynamic>{'lat': req.startLat, 'lng': req.startLng},
      'region_id': req.regionSlug,
      'start_date': startDate.toIso8601String(),
      'days': req.days,
      'budget_band': req.budget.name,
      'vehicle_type': req.vehicle.name,
      'people': req.people,
      'alerts': _data.alertsFor(req.regionSlug),
    };
    return _compose(base, _splitIntoDays(route, start, startDate, req.days, perDay), const {}, 1, now);
  }

  Json reroute(Json current, RerouteRequest req, DateTime now) {
    final plan = _plannedDays(current);
    final used = plan.expand((d) => d).map((p) => p.str('id')).toSet();
    final spare = _data.placesIn(current.str('region_id'))
        .where((p) => !used.contains(p.str('id')) && !req.excluded.contains(p.str('id')))
        .toList()
      ..sort((a, b) => b.dbl('popularity').compareTo(a.dbl('popularity')));

    final next = <List<Json>>[];
    var from = _start(current);
    for (final (i, day) in plan.indexed) {
      if (req.dayIndex != null && req.dayIndex != i) {
        next.add(day);
      } else {
        final kept = day.where((p) => req.locked.contains(p.str('id'))).toList();
        final free = day.where((p) => !req.locked.contains(p.str('id'))).toList();
        final keepCount = (free.length * req.stability).round();
        kept.addAll(free.take(keepCount));
        for (final old in free.skip(keepCount)) {
          kept.add(spare.isEmpty ? old : spare.removeAt(0));
        }
        next.add(_nearestFirst(kept, from));
      }
      if (next.last.isNotEmpty) from = _point(next.last.last);
    }
    return _compose(current, next, req.locked, current.integer('version') + 1, now);
  }

  List<List<Json>> _plannedDays(Json trip) => (trip['itinerary'] as List<dynamic>)
      .cast<Json>()
      .map((d) => (d['stops'] as List<dynamic>).cast<Json>().map((s) => s.obj('place')).toList())
      .toList();

  LatLng _point(Json place) => LatLng(place.dbl('lat'), place.dbl('lng'));

  LatLng _start(Json trip) => LatLng(trip.obj('start').dbl('lat'), trip.obj('start').dbl('lng'));

  double _meters(LatLng a, LatLng b) => _distance.as(LengthUnit.Meter, a, b) * DummyConstants.roadFactor;

  int _seconds(double meters) =>
      (meters / (DummyConstants.averageSpeedKmh * _metersPerKm) * _secondsPerHour).round();

  List<Json> _nearestFirst(List<Json> places, LatLng start) {
    final left = [...places];
    final ordered = <Json>[];
    var here = start;
    while (left.isNotEmpty) {
      left.sort((a, b) => _meters(here, _point(a)).compareTo(_meters(here, _point(b))));
      final next = left.removeAt(0);
      ordered.add(next);
      here = _point(next);
    }
    return ordered;
  }

  DateTime _dayStart(DateTime date, int index) => DateTime(
        date.year,
        date.month,
        date.day,
        index == 0 ? DummyConstants.firstDayStartHour : DummyConstants.otherDayStartHour,
      );

  /// Fills each day until its stop count or the end of daylight.
  List<List<Json>> _splitIntoDays(List<Json> route, LatLng start, DateTime date, int days, int perDay) {
    final plan = <List<Json>>[];
    var at = 0;
    var here = start;
    for (var i = 0; i < days; i++) {
      final day = <Json>[];
      final date0 = date.add(Duration(days: i));
      final end = DateTime(date0.year, date0.month, date0.day, DummyConstants.dayEndHour);
      var clock = _dayStart(date0, i);
      while (at < route.length && day.length < perDay) {
        final place = route[at];
        final done = clock
            .add(Duration(seconds: _seconds(_meters(here, _point(place)))))
            .add(Duration(minutes: place.integer('visit_duration_min')));
        if (day.isNotEmpty && done.isAfter(end)) break;
        day.add(place);
        clock = done;
        here = _point(place);
        at++;
      }
      plan.add(day);
    }
    return plan;
  }

  Json _compose(Json base, List<List<Json>> plan, Set<String> locked, int version, DateTime now) {
    final startDate = DateTime.parse(base.str('start_date'));
    final weather = _data.weather;
    var here = _start(base);
    var totalMeters = 0.0;
    var totalSeconds = 0;
    var hidden = 0;
    var entry = 0;
    final people = base.integer('people', 1);

    final itinerary = <Json>[];
    for (final (i, places) in plan.indexed) {
      final date = startDate.add(Duration(days: i));
      var clock = _dayStart(date, i);
      final stops = <Json>[];
      for (final p in places) {
        final meters = _meters(here, _point(p));
        final seconds = _seconds(meters);
        final arrive = clock.add(Duration(seconds: seconds));
        final depart = arrive.add(Duration(minutes: p.integer('visit_duration_min')));
        stops.add(<String, dynamic>{
          'place': p,
          'arrive_at': arrive.toIso8601String(),
          'depart_at': depart.toIso8601String(),
          'travel_seconds': seconds,
          'travel_meters': meters.round(),
          'locked': locked.contains(p.str('id')),
        });
        totalMeters += meters;
        totalSeconds += seconds;
        if (p.boolean('is_hidden')) hidden++;
        entry += p.integer('entry_fee_pkr') * people;
        clock = depart;
        here = _point(p);
      }
      itinerary.add(<String, dynamic>{
        'day_index': i,
        'date': date.toIso8601String(),
        'stops': stops,
        'weather': weather[i % weather.length],
      });
    }

    final days = base.integer('days');
    final band = BudgetBand.values.byName(base.str('budget_band'));
    final vehicle = VehicleType.values.byName(base.str('vehicle_type'));
    final km = totalMeters / _metersPerKm;
    final fuel = (km * DummyConstants.fuelPkrPerKm[vehicle]!).round();
    final food = DummyConstants.foodPkrPerPersonDay[band]! * people * days;
    final stay = DummyConstants.stayPkrPerNight[band]! * math.max(days - 1, 0);

    return <String, dynamic>{
      ...base,
      'version': version,
      'created_at': now.toIso8601String(),
      'itinerary': itinerary,
      'summary': <String, dynamic>{
        'total_travel_km': double.parse(km.toStringAsFixed(1)),
        'total_travel_min': totalSeconds ~/ Duration.secondsPerMinute,
        'hidden_spots': hidden,
        'budget_pkr': <String, dynamic>{
          'fuel': fuel,
          'entry': entry,
          'food': food,
          'stay': stay,
          'total': fuel + entry + food + stay,
        },
      },
    };
  }
}
