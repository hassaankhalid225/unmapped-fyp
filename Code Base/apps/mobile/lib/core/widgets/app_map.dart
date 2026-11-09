import 'dart:ui' as ui;

import 'package:flutter/material.dart';
import 'package:flutter_map/flutter_map.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:google_maps_flutter/google_maps_flutter.dart' as gm;
import 'package:latlong2/latlong.dart' hide Path;

import '../../features/offline/data/offline_tiles.dart';
import '../config/env.dart';
import '../constants/app_constants.dart';
import '../theme/app_colors.dart';
import '../theme/app_spacing.dart';
import 'milestone.dart';

class MapPin {
  const MapPin({required this.id, required this.point, required this.label, this.hidden = false, this.dimmed = false, this.onTap});
  final String id, label;
  final LatLng point;
  final bool hidden, dimmed;
  final VoidCallback? onTap;
}

class MapLine {
  const MapLine({required this.id, required this.points, required this.color, required this.width});
  final String id;
  final List<LatLng> points;
  final Color color;
  final int width;
}

/// The app's one map widget: Google Maps with a key, OSM until one is set.
class AppMap extends StatelessWidget {
  const AppMap({
    super.key,
    required this.pins,
    this.lines = const [],
    this.fit = const [],
    this.fitKey,
    this.padding = EdgeInsets.zero,
    this.onTap,
  });

  final List<MapPin> pins;
  final List<MapLine> lines;

  /// The camera frames these points, again whenever [fitKey] changes.
  final List<LatLng> fit;
  final Object? fitKey;
  final EdgeInsets padding;
  final ValueChanged<LatLng>? onTap;

  static const fitInset = 56.0;
  static const start = LatLng(AppConstants.pakistanCenterLat, AppConstants.pakistanCenterLng);

  @override
  Widget build(BuildContext context) => Env.hasGoogleMaps ? _GoogleMap(this) : _OsmMap(this);
}

class _GoogleMap extends StatefulWidget {
  const _GoogleMap(this.spec);
  final AppMap spec;

  @override
  State<_GoogleMap> createState() => _GoogleMapState();
}

class _GoogleMapState extends State<_GoogleMap> {
  static final _icons = <String, gm.BitmapDescriptor>{};
  gm.GoogleMapController? _map;

  gm.LatLng _g(LatLng p) => gm.LatLng(p.latitude, p.longitude);
  String _iconKey(MapPin p) => '${p.label}-${p.hidden}-${p.dimmed}';

  @override
  void didChangeDependencies() {
    super.didChangeDependencies();
    _loadIcons();
  }

  @override
  void didUpdateWidget(_GoogleMap old) {
    super.didUpdateWidget(old);
    _loadIcons();
    if (old.spec.fitKey != widget.spec.fitKey) _frame();
  }

  @override
  void dispose() {
    _map?.dispose();
    super.dispose();
  }

  Future<void> _loadIcons() async {
    final ratio = MediaQuery.devicePixelRatioOf(context);
    final missing = widget.spec.pins.where((p) => !_icons.containsKey(_iconKey(p))).toList();
    for (final p in missing) {
      _icons[_iconKey(p)] = await _renderPin(p, ratio);
    }
    if (missing.isNotEmpty && mounted) setState(() {});
  }

  /// Draws the same milestone pin the rest of the app uses.
  Future<gm.BitmapDescriptor> _renderPin(MapPin p, double ratio) async {
    final recorder = ui.PictureRecorder();
    final canvas = Canvas(recorder)..scale(ratio);
    const w = AppSizes.pinWidth, h = AppSizes.pinHeight, tip = 8.0;
    final color = (p.hidden ? AppColors.marigold : AppColors.teal).withValues(alpha: p.dimmed ? 0.45 : 1);
    final shape = Path()
      ..addRRect(RRect.fromRectAndRadius(const Rect.fromLTWH(1, 1, w - 2, h - tip), const Radius.circular(AppRadius.sm)))
      ..moveTo(w / 2 - tip, h - tip)
      ..lineTo(w / 2, h - 1)
      ..lineTo(w / 2 + tip, h - tip)
      ..close();
    canvas.drawPath(shape, Paint()..color = color);
    final label = TextPainter(
      textDirection: TextDirection.ltr,
      text: TextSpan(
        text: p.label,
        style: TextStyle(color: p.hidden ? AppColors.ink : AppColors.white, fontSize: 13, fontWeight: FontWeight.w700),
      ),
    )..layout();
    label.paint(canvas, Offset((w - label.width) / 2, (h - tip - label.height) / 2));
    final image = await recorder.endRecording().toImage((w * ratio).ceil(), (h * ratio).ceil());
    final bytes = await image.toByteData(format: ui.ImageByteFormat.png);
    return gm.BitmapDescriptor.bytes(bytes!.buffer.asUint8List(), imagePixelRatio: ratio);
  }

  void _frame() {
    final map = _map;
    final points = widget.spec.fit;
    if (map == null || points.isEmpty) return;
    if (points.length == 1) {
      map.animateCamera(gm.CameraUpdate.newLatLngZoom(_g(points.first), AppConstants.defaultMapZoom));
      return;
    }
    final lats = points.map((p) => p.latitude);
    final lngs = points.map((p) => p.longitude);
    double low(Iterable<double> v) => v.reduce((a, b) => a < b ? a : b);
    double high(Iterable<double> v) => v.reduce((a, b) => a > b ? a : b);
    map.animateCamera(
      gm.CameraUpdate.newLatLngBounds(
        gm.LatLngBounds(southwest: gm.LatLng(low(lats), low(lngs)), northeast: gm.LatLng(high(lats), high(lngs))),
        AppMap.fitInset,
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    final spec = widget.spec;
    return gm.GoogleMap(
      initialCameraPosition: gm.CameraPosition(
        target: _g(spec.fit.isEmpty ? AppMap.start : spec.fit.first),
        zoom: AppConstants.defaultMapZoom,
      ),
      padding: spec.padding,
      zoomControlsEnabled: false,
      mapToolbarEnabled: false,
      myLocationButtonEnabled: false,
      onTap: spec.onTap == null ? null : (p) => spec.onTap!(LatLng(p.latitude, p.longitude)),
      onMapCreated: (c) {
        _map = c;
        _frame();
      },
      polylines: {
        for (final l in spec.lines)
          gm.Polyline(
            polylineId: gm.PolylineId(l.id),
            points: l.points.map(_g).toList(),
            color: l.color,
            width: l.width,
            startCap: gm.Cap.roundCap,
            endCap: gm.Cap.roundCap,
          ),
      },
      markers: {
        for (final p in spec.pins)
          gm.Marker(
            markerId: gm.MarkerId(p.id),
            position: _g(p.point),
            icon: _icons[_iconKey(p)] ?? gm.BitmapDescriptor.defaultMarker,
            onTap: p.onTap,
          ),
      },
    );
  }
}

class _OsmMap extends ConsumerStatefulWidget {
  const _OsmMap(this.spec);
  final AppMap spec;

  @override
  ConsumerState<_OsmMap> createState() => _OsmMapState();
}

class _OsmMapState extends ConsumerState<_OsmMap> {
  final _map = MapController();
  bool _ready = false;

  CameraFit? _cameraFit(AppMap s) => s.fit.length < 2
      ? null
      : CameraFit.bounds(
          bounds: LatLngBounds.fromPoints(s.fit),
          padding: s.padding + const EdgeInsets.all(AppMap.fitInset),
        );

  @override
  void didUpdateWidget(_OsmMap old) {
    super.didUpdateWidget(old);
    if (!_ready || old.spec.fitKey == widget.spec.fitKey) return;
    final fit = _cameraFit(widget.spec);
    if (fit != null) {
      _map.fitCamera(fit);
    } else if (widget.spec.fit.isNotEmpty) {
      _map.move(widget.spec.fit.first, AppConstants.defaultMapZoom);
    }
  }

  @override
  Widget build(BuildContext context) {
    final spec = widget.spec;
    return FlutterMap(
      mapController: _map,
      options: MapOptions(
        initialCenter: spec.fit.isEmpty ? AppMap.start : spec.fit.first,
        initialZoom: AppConstants.defaultMapZoom,
        minZoom: AppConstants.minMapZoom,
        maxZoom: AppConstants.maxMapZoom,
        initialCameraFit: _cameraFit(spec),
        onMapReady: () => _ready = true,
        onTap: spec.onTap == null ? null : (_, p) => spec.onTap!(p),
      ),
      children: [
        TileLayer(
          urlTemplate: Env.mapTileUrl,
          userAgentPackageName: AppConstants.mapUserAgent,
          tileProvider: ref.watch(tileProviderProvider).valueOrNull ?? NetworkTileProvider(),
        ),
        PolylineLayer(
          polylines: [
            for (final l in spec.lines) Polyline(points: l.points, color: l.color, strokeWidth: l.width.toDouble()),
          ],
        ),
        MarkerLayer(
          markers: [
            for (final p in spec.pins)
              Marker(
                point: p.point,
                width: AppSizes.pinWidth,
                height: AppSizes.pinHeight,
                child: GestureDetector(
                  onTap: p.onTap,
                  child: MilestonePin(label: p.label, hidden: p.hidden, dimmed: p.dimmed),
                ),
              ),
          ],
        ),
        Padding(
          padding: EdgeInsets.only(bottom: spec.padding.bottom),
          child: const SimpleAttributionWidget(source: Text(AppConstants.mapAttribution)),
        ),
      ],
    );
  }
}
