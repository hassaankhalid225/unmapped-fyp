import 'dart:convert';

import 'package:dio/dio.dart';
import 'package:flutter/foundation.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:latlong2/latlong.dart';

import '../../shared/models/json.dart';
import '../config/env.dart';
import '../constants/app_constants.dart';
import '../storage/local_cache.dart';
import '../utils/logger.dart';

final googleApiProvider = Provider<GoogleApi>((ref) => GoogleApi(ref.watch(localCacheProvider)));

class PlaceSuggestion {
  const PlaceSuggestion({required this.id, required this.name, required this.detail});
  final String id, name, detail;
}

class PlaceFix {
  const PlaceFix({required this.name, required this.point});
  final String name;
  final LatLng point;
}

class NearbyPlace {
  const NearbyPlace({required this.name, required this.address, required this.point, this.rating, this.openNow});
  final String name, address;
  final LatLng point;
  final double? rating;
  final bool? openNow;
}

/// Decodes Google's encoded polyline format (precision 5).
List<LatLng> decodePolyline(String encoded) {
  final points = <LatLng>[];
  var index = 0, lat = 0, lng = 0;
  int next() {
    var result = 0, shift = 0, byte = 0;
    do {
      byte = encoded.codeUnitAt(index++) - 63;
      result |= (byte & 0x1f) << shift;
      shift += 5;
    } while (byte >= 0x20);
    return (result & 1) != 0 ? ~(result >> 1) : result >> 1;
  }

  while (index < encoded.length) {
    lat += next();
    lng += next();
    points.add(LatLng(lat / 1e5, lng / 1e5));
  }
  return points;
}

/// Routes API and Places API (New). Calls use field masks and a local cache,
/// because Google bills by request and by the fields asked for.
class GoogleApi {
  GoogleApi(this._cache);
  final LocalCache _cache;

  final _dio = Dio(
    BaseOptions(
      connectTimeout: AppConstants.connectTimeout,
      receiveTimeout: AppConstants.receiveTimeout,
      // A key restricted to our apps only works when the app says who it is.
      headers: {
        'X-Goog-Api-Key': Env.googleMapsKey,
        if (defaultTargetPlatform == TargetPlatform.iOS)
          'X-Ios-Bundle-Identifier': AppConstants.iosBundleId
        else ...{
          'X-Android-Package': AppConstants.androidPackage,
          'X-Android-Cert': Env.googleAndroidCert,
        },
      },
    ),
  );

  static const _routes = 'https://routes.googleapis.com/directions/v2:computeRoutes';
  static const _places = 'https://places.googleapis.com/v1';
  static const _fieldMask = 'X-Goog-FieldMask';

  Options _mask(String fields) => Options(headers: {_fieldMask: fields});

  Json _waypoint(LatLng p) => {
        'location': {
          'latLng': {'latitude': p.latitude, 'longitude': p.longitude},
        },
      };

  /// Road geometry through the points. Uses Google Routes if configured,
  /// with automatic fallback to OSRM (OpenStreetMap routing) so winding mountain
  /// road curves are always drawn smoothly even without Google billing.
  Future<List<LatLng>?> road(List<LatLng> points) async {
    if (points.length < 2) return null;
    if (Env.hasGoogleMaps) {
      final key = points.map((p) => '${p.latitude.toStringAsFixed(4)},${p.longitude.toStringAsFixed(4)}').join('|');
      final cached = _cache.readRoute(key, AppConstants.googleRouteCacheLife);
      if (cached != null) return decodePolyline(cached);
      try {
        final res = await _dio.post<Json>(
          _routes,
          options: _mask('routes.polyline.encodedPolyline'),
          data: {
            'origin': _waypoint(points.first),
            'destination': _waypoint(points.last),
            'intermediates': [for (final p in points.sublist(1, points.length - 1)) _waypoint(p)],
            'travelMode': 'DRIVE',
          },
        );
        final routes = res.data?['routes'] as List<dynamic>?;
        if (routes != null && routes.isNotEmpty) {
          final encoded = (routes.first as Json).obj('polyline').str('encodedPolyline');
          await _cache.saveRoute(key, encoded);
          return decodePolyline(encoded);
        }
      } on DioException catch (e) {
        AppLogger.d('google route failed, trying osrm', e);
      }
    }
    return _osrmRoad(points);
  }

  Future<List<LatLng>?> _osrmRoad(List<LatLng> points) async {
    final key = 'osrm:${points.map((p) => '${p.latitude.toStringAsFixed(4)},${p.longitude.toStringAsFixed(4)}').join('|')}';
    final cached = _cache.readRoute(key, AppConstants.googleRouteCacheLife);
    if (cached != null) return decodePolyline(cached);
    try {
      final coords = points.map((p) => '${p.longitude.toStringAsFixed(5)},${p.latitude.toStringAsFixed(5)}').join(';');
      final res = await Dio().get<Json>(
        'https://router.project-osrm.org/route/v1/driving/$coords',
        queryParameters: {'overview': 'full', 'geometries': 'polyline'},
        options: Options(receiveTimeout: const Duration(seconds: 4), sendTimeout: const Duration(seconds: 3)),
      );
      final routes = res.data?['routes'] as List<dynamic>?;
      if (routes == null || routes.isEmpty) return null;
      final encoded = (routes.first as Json).str('geometry');
      await _cache.saveRoute(key, encoded);
      return decodePolyline(encoded);
    } catch (e) {
      AppLogger.d('osrm route failed', e);
      return null;
    }
  }

  /// The session token ties these calls to one billed autocomplete session.
  Future<List<PlaceSuggestion>> autocomplete(String input, String session) async {
    final res = await _dio.post<Json>(
      '$_places/places:autocomplete',
      options: _mask(
        'suggestions.placePrediction.placeId,'
        'suggestions.placePrediction.structuredFormat',
      ),
      data: {'input': input, 'sessionToken': session, 'includedRegionCodes': AppConstants.googleRegionCodes},
    );
    final found = (res.data?['suggestions'] as List<dynamic>?) ?? const [];
    return found.cast<Json>().map((s) {
      final p = s.obj('placePrediction');
      final format = p.obj('structuredFormat');
      return PlaceSuggestion(
        id: p.str('placeId'),
        name: format.obj('mainText').str('text'),
        detail: format.objOrNull('secondaryText')?.strOrNull('text') ?? '',
      );
    }).toList();
  }

  Future<PlaceFix> placeFix(PlaceSuggestion s, String session) async {
    final res = await _dio.get<Json>(
      '$_places/places/${s.id}',
      queryParameters: {'sessionToken': session},
      options: _mask('location'),
    );
    final at = res.data!.obj('location');
    return PlaceFix(name: s.name, point: LatLng(at.dbl('latitude'), at.dbl('longitude')));
  }

  Future<List<NearbyPlace>> nearby(LatLng center, String type) async {
    final res = await _dio.post<Json>(
      '$_places/places:searchNearby',
      options: _mask(
        'places.displayName,places.shortFormattedAddress,places.location,'
        'places.rating,places.currentOpeningHours.openNow',
      ),
      data: {
        'includedTypes': [type],
        'maxResultCount': AppConstants.googleNearbyLimit,
        'rankPreference': 'DISTANCE',
        'locationRestriction': {
          'circle': {
            'center': {'latitude': center.latitude, 'longitude': center.longitude},
            'radius': AppConstants.googleNearbyRadiusMeters,
          },
        },
      },
    );
    final found = (res.data?['places'] as List<dynamic>?) ?? const [];
    return found.cast<Json>().map((p) {
      final at = p.obj('location');
      return NearbyPlace(
        name: p.obj('displayName').str('text'),
        address: p.strOrNull('shortFormattedAddress') ?? '',
        point: LatLng(at.dbl('latitude'), at.dbl('longitude')),
        rating: p.dblOrNull('rating'),
        openNow: p.objOrNull('currentOpeningHours')?['openNow'] as bool?,
      );
    }).toList();
  }

  static String sessionToken() => base64Url.encode(utf8.encode('${DateTime.now().microsecondsSinceEpoch}'));
}
