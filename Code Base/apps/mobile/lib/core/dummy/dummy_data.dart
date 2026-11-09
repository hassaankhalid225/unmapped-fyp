import 'dart:convert';

import 'package:flutter/services.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../shared/models/json.dart';
import '../constants/dummy_constants.dart';

/// Loaded once in main() and overridden into the ProviderScope.
final dummyDataProvider = Provider<DummyData>((_) => throw UnimplementedError('Set in main()'));

/// The app's content while it is not attached to the API.
class DummyData {
  DummyData(Json source)
      : regions = (source['regions'] as List<dynamic>).cast<Json>(),
        places = (source['places'] as List<dynamic>).cast<Json>(),
        weather = (source['weather'] as List<dynamic>).cast<Json>(),
        _alerts = source.obj('alerts'),
        cities = (source['cities'] as List<dynamic>).cast<Json>(),
        destinations = (source['destinations'] as List<dynamic>).cast<Json>(),
        reviewTemplates = (source['review_templates'] as List<dynamic>).cast<Json>(),
        guides = (source['guides'] as List<dynamic>).cast<Json>(),
        notifications = (source['notifications'] as List<dynamic>).cast<Json>(),
        faq = (source['faq'] as List<dynamic>).cast<Json>(),
        contacts = (source['contacts'] as List<dynamic>).cast<Json>(),
        groupMembers = (source['group_members'] as List<dynamic>).cast<Json>(),
        essentials = source.obj('essentials');

  final List<Json> cities, destinations, reviewTemplates, guides, notifications, faq, contacts, groupMembers;
  final Json essentials;

  final List<Json> regions;
  final List<Json> places;
  final List<Json> weather;
  final Json _alerts;

  static Future<DummyData> load() async =>
      DummyData(jsonDecode(await rootBundle.loadString(DummyConstants.dataAsset)) as Json);

  static const _customPrefix = 'at_';
  static const _stopSeparator = '__';

  /// A destination anywhere in Pakistan. Its id carries its name and position,
  /// so trips and place pages rebuild from the id alone.
  static String customRegionId(String name, double lat, double lng) =>
      '$_customPrefix${lat.toStringAsFixed(4)}_${lng.toStringAsFixed(4)}_${Uri.encodeComponent(name)}';

  Json _customRegion(String id) {
    final parts = id.split('_');
    return <String, dynamic>{
      'id': id,
      'slug': id,
      'name': Uri.decodeComponent(parts.sublist(3).join('_')),
      'center_lat': double.parse(parts[1]),
      'center_lng': double.parse(parts[2]),
    };
  }

  List<Json> _customPlaces(String regionId) {
    final region = _customRegion(regionId);
    return [
      for (final (i, (suffix, category, dLat, dLng, visit, hidden)) in DummyConstants.stopTemplates.indexed)
        <String, dynamic>{
          'id': '$regionId$_stopSeparator$i',
          'region_id': regionId,
          'name': '${region.str('name')} $suffix',
          'category': category,
          'lat': region.dbl('center_lat') + dLat,
          'lng': region.dbl('center_lng') + dLng,
          'is_hidden': hidden,
          'credibility': DummyConstants.stopCredibility,
          'safety_tier': DummyConstants.stopSafety,
          'description': DummyConstants.stopDescription,
          'access_difficulty': DummyConstants.stopAccess,
          'best_months': const <int>[],
          'visit_duration_min': visit,
          'entry_fee_pkr': 0,
          'photos': const <Json>[],
          'rating_count': 0,
          'popularity': DummyConstants.stopPopularity,
        },
    ];
  }

  List<Json> placesIn(String regionId) => regionId.startsWith(_customPrefix)
      ? _customPlaces(regionId)
      : places.where((p) => p.str('region_id') == regionId).toList();

  Json place(String id) {
    if (!id.startsWith(_customPrefix)) return places.firstWhere((p) => p.str('id') == id);
    final regionId = id.split(_stopSeparator).first;
    return _customPlaces(regionId).firstWhere((p) => p.str('id') == id);
  }

  /// Same few reviews for a place every time, different between places.
  List<Json> reviewsFor(String placeId) {
    final offset = placeId.hashCode.abs() % reviewTemplates.length;
    return [for (var i = 0; i < reviewCount; i++) reviewTemplates[(offset + i) % reviewTemplates.length]];
  }

  static const reviewCount = 4;

  Json guide(String id) => guides.firstWhere((g) => g.str('id') == id);

  Json region(String id) =>
      id.startsWith(_customPrefix) ? _customRegion(id) : regions.firstWhere((r) => r.str('id') == id);

  List<dynamic> alertsFor(String regionId) => (_alerts[regionId] as List<dynamic>?) ?? const [];
}
