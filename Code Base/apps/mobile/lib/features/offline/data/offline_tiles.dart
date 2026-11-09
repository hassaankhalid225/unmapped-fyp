import 'dart:io';
import 'dart:math' as math;

import 'package:dio/dio.dart';
import 'package:flutter/painting.dart';
import 'package:flutter_map/flutter_map.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:path_provider/path_provider.dart';

import '../../../core/config/env.dart';
import '../../../core/constants/app_constants.dart';
import '../../../core/utils/logger.dart';

final offlineTilesProvider = Provider<OfflineTiles>((_) => OfflineTiles());

/// Stores map tiles on disk at `<support>/tiles/z/x/y.png` and serves them offline.
class OfflineTiles {
  static const maxTilesPerTrip = 4000;
  static const _concurrency = 6;
  Directory? _root;

  Future<Directory> _dir() async =>
      _root ??= Directory('${(await getApplicationSupportDirectory()).path}/tiles')..createSync(recursive: true);

  static int _x(double lng, int z) => ((lng + 180) / 360 * (1 << z)).floor();
  static int _y(double lat, int z) {
    final r = lat * math.pi / 180;
    return ((1 - math.log(math.tan(r) + 1 / math.cos(r)) / math.pi) / 2 * (1 << z)).floor();
  }

  /// bbox = (minLng, minLat, maxLng, maxLat). Returns tiles downloaded.
  Future<int> prefetch(List<double> bbox, int minZoom, int maxZoom) async {
    if (!Env.allowTilePrefetch) return 0;
    final root = await _dir();
    final jobs = <(int, int, int)>[];
    for (var z = minZoom; z <= maxZoom; z++) {
      for (var x = _x(bbox[0], z); x <= _x(bbox[2], z); x++) {
        for (var y = _y(bbox[3], z); y <= _y(bbox[1], z); y++) {
          if (!File('${root.path}/$z/$x/$y.png').existsSync()) jobs.add((z, x, y));
          if (jobs.length >= maxTilesPerTrip) break;
        }
      }
    }
    final dio = Dio(BaseOptions(headers: {'User-Agent': AppConstants.mapUserAgent}));
    var done = 0;
    for (var i = 0; i < jobs.length; i += _concurrency) {
      await Future.wait(jobs.skip(i).take(_concurrency).map((j) async {
        final (z, x, y) = j;
        final url = Env.mapTileUrl.replaceAll('{z}', '$z').replaceAll('{x}', '$x').replaceAll('{y}', '$y');
        try {
          await dio.download(url, '${root.path}/$z/$x/$y.png');
          done++;
        } catch (e) {
          AppLogger.d('tile failed $z/$x/$y', e);
        }
      }));
    }
    return done;
  }

  Future<OfflineFirstTileProvider> tileProvider() async => OfflineFirstTileProvider((await _dir()).path);
}

/// Uses a saved tile if present, otherwise the network.
class OfflineFirstTileProvider extends TileProvider {
  OfflineFirstTileProvider(this.root);
  final String root;

  @override
  ImageProvider getImage(TileCoordinates coordinates, TileLayer options) {
    final f = File('$root/${coordinates.z}/${coordinates.x}/${coordinates.y}.png');
    return f.existsSync() ? FileImage(f) : NetworkImage(getTileUrl(coordinates, options));
  }
}

/// Resolved once; the map falls back to network tiles until it is ready.
final tileProviderProvider = FutureProvider<TileProvider>((ref) => ref.watch(offlineTilesProvider).tileProvider());
