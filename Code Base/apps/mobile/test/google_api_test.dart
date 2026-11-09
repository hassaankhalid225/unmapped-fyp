import 'package:flutter_test/flutter_test.dart';
import 'package:unmapped/core/google/google_api.dart';

void main() {
  test('decodes Google encoded polyline sample', () {
    final points = decodePolyline('_p~iF~ps|U_ulLnnqC_mqNvxq`@');
    expect(points, hasLength(3));
    expect(points.first.latitude, closeTo(38.5, 1e-5));
    expect(points.first.longitude, closeTo(-120.2, 1e-5));
    expect(points.last.latitude, closeTo(43.252, 1e-5));
    expect(points.last.longitude, closeTo(-126.453, 1e-5));
  });
}
