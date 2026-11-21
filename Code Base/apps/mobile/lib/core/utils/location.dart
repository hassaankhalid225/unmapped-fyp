import 'package:geolocator/geolocator.dart';
import 'package:latlong2/latlong.dart';

/// The phone's position, asking for permission when needed. Null when refused or there is no fix.
Future<LatLng?> currentPosition() async {
  try {
    var perm = await Geolocator.checkPermission();
    if (perm == LocationPermission.denied) perm = await Geolocator.requestPermission();
    if (perm == LocationPermission.denied || perm == LocationPermission.deniedForever) return null;
    final pos = await Geolocator.getCurrentPosition();
    return LatLng(pos.latitude, pos.longitude);
  } on Exception {
    return null;
  }
}
