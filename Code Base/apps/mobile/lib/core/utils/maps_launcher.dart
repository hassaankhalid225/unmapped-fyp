import 'package:latlong2/latlong.dart';
import 'package:url_launcher/url_launcher.dart';

/// Hands turn-by-turn navigation to the Google Maps app.
Future<void> openDirections(LatLng to) => launchUrl(
      Uri.https('www.google.com', '/maps/dir/', {'api': '1', 'destination': '${to.latitude},${to.longitude}'}),
      mode: LaunchMode.externalApplication,
    );
