import 'dart:convert';

import 'package:flutter/services.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../shared/models/json.dart';
import '../constants/asset_paths.dart';

/// Loaded once in main() and overridden into the ProviderScope.
final referenceContentProvider = Provider<ReferenceContent>((_) => throw UnimplementedError('Set in main()'));

/// Static reference content bundled with the app. Nothing here comes from (or goes to) the API:
/// FAQ answers, the list of common start cities, and an offline essentials list that the
/// "What's nearby" screen shows only when no Google Maps key is configured.
class ReferenceContent {
  ReferenceContent(Json source)
      : faq = (source['faq'] as List<dynamic>).cast<Json>(),
        cities = (source['cities'] as List<dynamic>).cast<Json>(),
        essentials = source.obj('essentials');

  final List<Json> faq;
  final List<Json> cities;
  final Json essentials;

  static Future<ReferenceContent> load() async =>
      ReferenceContent(jsonDecode(await rootBundle.loadString(AssetPaths.referenceContent)) as Json);
}
