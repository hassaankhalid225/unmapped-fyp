import 'package:latlong2/latlong.dart';

import '../../../core/constants/app_enums.dart';
import '../../../shared/models/json.dart';
import '../../../shared/models/place.dart';

class Region {
  const Region({required this.id, required this.slug, required this.name, required this.centerLat, required this.centerLng});
  final String id;
  final String slug;
  final String name;
  final double centerLat;
  final double centerLng;

  static const _nameSeparator = ' & ';

  /// "Swat & Malam Jabba" → "Swat".
  String get shortName => name.split(_nameSeparator).first;

  /// "Swat & Malam Jabba" → "Malam Jabba"; null when the name has one part.
  String? get subName => name.contains(_nameSeparator) ? name.split(_nameSeparator).last : null;

  factory Region.fromJson(Json j) => Region(
        id: j.str('id'),
        slug: j.str('slug'),
        name: j.str('name'),
        centerLat: j.dbl('center_lat'),
        centerLng: j.dbl('center_lng'),
      );
}

class TripRequest {
  const TripRequest({
    required this.regionSlug,
    required this.startLat,
    required this.startLng,
    required this.startLabel,
    required this.startDate,
    required this.days,
    required this.pace,
    required this.interests,
    required this.budget,
    required this.vehicle,
    this.people = 1,
  });

  final String regionSlug;
  final double startLat;
  final double startLng;
  final String startLabel;
  final DateTime startDate;
  final int days;
  final Pace pace;
  final Set<PlaceCategory> interests;
  final BudgetBand budget;
  final VehicleType vehicle;
  final int people;

  Json toJson() => {
        'region_slug': regionSlug,
        'start': {'lat': startLat, 'lng': startLng, 'label': startLabel},
        'start_date': startDate.toIso8601String().substring(0, 10),
        'days': days,
        'pace': pace.name,
        'interests': interests.map((e) => e.name).toList(),
        'budget_band': budget.name,
        'vehicle_type': vehicle.api,
        'people': people,
      };
}

class WeatherDay {
  const WeatherDay({required this.code, required this.summary, this.tMax, this.tMin});
  final int code;
  final String summary;
  final double? tMax;
  final double? tMin;

  factory WeatherDay.fromJson(Json j) =>
      WeatherDay(code: j.integer('code'), summary: j.str('summary'), tMax: j.dblOrNull('t_max'), tMin: j.dblOrNull('t_min'));
}

class Stop {
  const Stop({
    required this.place,
    required this.arriveAt,
    required this.departAt,
    required this.travelSeconds,
    required this.travelMeters,
    required this.locked,
  });

  final PlaceSummary place;
  final DateTime arriveAt;
  final DateTime departAt;
  final int travelSeconds;
  final int travelMeters;
  final bool locked;

  factory Stop.fromJson(Json j) => Stop(
        place: PlaceSummary.fromJson(j.obj('place')),
        arriveAt: j.date('arrive_at'),
        departAt: j.date('depart_at'),
        travelSeconds: j.integer('travel_seconds'),
        travelMeters: j.integer('travel_meters'),
        locked: j.boolean('locked'),
      );
}

class TripDay {
  const TripDay({required this.index, required this.date, required this.stops, this.weather, this.roadPolyline = const []});
  final int index;
  final DateTime date;
  final List<Stop> stops;
  final WeatherDay? weather;
  final List<LatLng> roadPolyline;

  factory TripDay.fromJson(Json j) => TripDay(
        index: j.integer('day_index'),
        date: j.date('date'),
        stops: j.list('stops', Stop.fromJson),
        weather: j.objOrNull('weather') == null ? null : WeatherDay.fromJson(j.obj('weather')),
        roadPolyline: (j['route_polyline'] as List<dynamic>?)
                ?.map((pt) => LatLng(((pt as List)[0] as num).toDouble(), (pt[1] as num).toDouble()))
                .toList() ??
            const [],
      );
}

class Budget {
  const Budget({required this.fuel, required this.entry, required this.food, required this.stay, required this.total});
  final int fuel, entry, food, stay, total;

  factory Budget.fromJson(Json j) => Budget(
        fuel: j.integer('fuel'),
        entry: j.integer('entry'),
        food: j.integer('food'),
        stay: j.integer('stay'),
        total: j.integer('total'),
      );
}

class HazardAlert {
  const HazardAlert({required this.id, required this.title, required this.severity, required this.type, this.description});
  final String id, title, severity, type;
  final String? description;

  factory HazardAlert.fromJson(Json j) => HazardAlert(
        id: j.str('id'),
        title: j.str('title'),
        severity: j.str('severity'),
        type: j.str('type'),
        description: j.strOrNull('description'),
      );
}

class Trip {
  const Trip({
    required this.id,
    required this.title,
    required this.startDate,
    required this.days,
    required this.version,
    required this.itinerary,
    required this.totalKm,
    required this.totalMin,
    required this.hiddenSpots,
    required this.budget,
    required this.alerts,
    this.startLabel,
  });

  final String id;
  final String title;
  final String? startLabel;
  final DateTime startDate;
  final int days;
  final int version;
  final List<TripDay> itinerary;
  final double totalKm;
  final int totalMin;
  final int hiddenSpots;
  final Budget budget;
  final List<HazardAlert> alerts;

  Iterable<Stop> get allStops => itinerary.expand((d) => d.stops);

  factory Trip.fromJson(Json j) {
    final s = j.obj('summary');
    return Trip(
      id: j.str('id'),
      title: j.str('title'),
      startLabel: j.strOrNull('start_label'),
      startDate: j.date('start_date'),
      days: j.integer('days'),
      version: j.integer('version', 1),
      itinerary: j.list('itinerary', TripDay.fromJson),
      totalKm: s.dbl('total_travel_km'),
      totalMin: s.integer('total_travel_min'),
      hiddenSpots: s.integer('hidden_spots'),
      budget: Budget.fromJson(s.obj('budget_pkr')),
      alerts: j.list('alerts', HazardAlert.fromJson),
    );
  }
}

class TripListItem {
  const TripListItem({required this.id, required this.title, required this.startDate, required this.days});
  final String id, title;
  final DateTime startDate;
  final int days;

  factory TripListItem.fromJson(Json j) =>
      TripListItem(id: j.str('id'), title: j.str('title'), startDate: j.date('start_date'), days: j.integer('days'));
}

class TripVersion {
  const TripVersion({required this.number, this.createdAt, this.totalKm});
  final int number;
  final DateTime? createdAt;
  final double? totalKm;

  factory TripVersion.fromJson(Json j) => TripVersion(
        number: j.integer('version_no'),
        createdAt: j['created_at'] == null ? null : j.date('created_at'),
        totalKm: j.objOrNull('summary')?.dblOrNull('total_travel_km'),
      );
}

class RerouteRequest {
  const RerouteRequest({
    this.dayIndex,
    this.locked = const {},
    this.excluded = const {},
    this.stability = 0.5,
  });

  final int? dayIndex; // null = whole trip
  final Set<String> locked;
  final Set<String> excluded;
  final double stability;

  Json toJson() => {
        'scope': dayIndex == null ? 'trip' : 'day',
        'day_index': dayIndex,
        'locked_place_ids': locked.toList(),
        'excluded_place_ids': excluded.toList(),
        'stability_ratio': stability,
      };
}
