import 'package:latlong2/latlong.dart';

import '../../../core/constants/app_enums.dart';
import '../../../shared/models/json.dart';
import '../../../shared/models/place.dart';

export '../../../shared/models/region.dart';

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
  const WeatherDay({required this.code, required this.summary, this.tMax, this.tMin, this.date, this.precipMm});
  final int code;
  final String summary;
  final double? tMax;
  final double? tMin;
  final DateTime? date;
  final double? precipMm;

  factory WeatherDay.fromJson(Json j) => WeatherDay(
        code: j.integer('code'),
        summary: j.strOrNull('summary') ?? '',
        tMax: j.dblOrNull('t_max'),
        tMin: j.dblOrNull('t_min'),
        date: DateTime.tryParse(j.strOrNull('date') ?? ''),
        precipMm: j.dblOrNull('precip_mm'),
      );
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

/// HazardOut: a road closure, landslide, snow or weather warning. Always overrides the plan.
class HazardAlert {
  const HazardAlert({
    required this.id,
    required this.title,
    required this.severity,
    required this.type,
    this.description,
    this.source,
    this.validTo,
  });
  final String id, title, severity, type;
  final String? description;
  final String? source;
  final DateTime? validTo;

  factory HazardAlert.fromJson(Json j) => HazardAlert(
        id: j.str('id'),
        title: j.str('title'),
        severity: j.str('severity'),
        type: j.str('type'),
        description: j.strOrNull('description'),
        source: j.strOrNull('source'),
        validTo: j.dateOrNull('valid_to'),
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
    this.regionId,
    this.status,
    this.warnings = const [],
    this.rerouteSuggested = false,
  });

  /// Server hint: a new hazard affects this plan, re-routing is recommended.
  final bool rerouteSuggested;

  final String id;
  final String title;
  final String? regionId;
  final String? status;

  /// Planner notes, e.g. "Day 2 is over the daily driving limit".
  final List<String> warnings;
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
      regionId: j.strOrNull('region_id'),
      status: j.strOrNull('status'),
      warnings: s.strings('warnings'),
      rerouteSuggested: j.boolean('reroute_suggested'),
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
  const TripListItem({
    required this.id,
    required this.title,
    required this.startDate,
    required this.days,
    this.regionId,
    this.status,
    this.version = 1,
  });
  final String id, title;
  final DateTime startDate;
  final int days;
  final String? regionId;
  final String? status;
  final int version;

  factory TripListItem.fromJson(Json j) => TripListItem(
        id: j.str('id'),
        title: j.str('title'),
        startDate: j.date('start_date'),
        days: j.integer('days'),
        regionId: j.strOrNull('region_id'),
        status: j.strOrNull('status'),
        version: j.integer('version', 1),
      );

  factory TripListItem.fromTrip(Trip t) =>
      TripListItem(id: t.id, title: t.title, startDate: t.startDate, days: t.days, regionId: t.regionId, status: t.status, version: t.version);
}

/// GET /trips/{id}/offline-bundle: everything needed to open the trip with no signal.
class OfflineBundle {
  const OfflineBundle({
    required this.trip,
    required this.tileBbox,
    required this.minZoom,
    required this.maxZoom,
    required this.emergencyContacts,
    this.generatedAt,
  });

  final Trip trip;
  final List<double> tileBbox;
  final int minZoom, maxZoom;
  final List<(String, String)> emergencyContacts;
  final DateTime? generatedAt;

  factory OfflineBundle.fromJson(Json j) {
    final zoom = (j['tile_zoom'] as List<dynamic>?)?.cast<num>() ?? const [8, 15];
    return OfflineBundle(
      trip: Trip.fromJson(j.obj('trip')),
      tileBbox: ((j['tile_bbox'] as List<dynamic>?) ?? const []).cast<num>().map((e) => e.toDouble()).toList(),
      minZoom: zoom.first.toInt(),
      maxZoom: zoom.last.toInt(),
      emergencyContacts: [
        for (final c in ((j['emergency_contacts'] as List<dynamic>?) ?? const []).cast<Json>())
          (c.strOrNull('name') ?? c.strOrNull('label') ?? '', c.strOrNull('phone') ?? c.strOrNull('number') ?? ''),
      ],
      generatedAt: j.dateOrNull('generated_at'),
    );
  }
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
