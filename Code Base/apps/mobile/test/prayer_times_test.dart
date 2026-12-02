import 'package:flutter_test/flutter_test.dart';
import 'package:unmapped/features/trips/domain/prayer_times.dart';

const _isbLat = 33.6844, _isbLng = 73.0479;
const _kalamLat = 35.4902, _kalamLng = 72.5797;

int _min(DateTime t) => t.hour * 60 + t.minute;

void main() {
  group('PrayerTimes (Karachi 18°, Hanafi, PKT)', () {
    test('Islamabad winter day is in the published range', () {
      final d = PrayerTimes.forDay(DateTime(2027, 1, 1), _isbLat, _isbLng);
      // Reference values for 1 Jan (solar declination ≈ -23°, equation of time ≈ -3.5 min):
      // Fajr ~05:45, Sunrise ~07:08, Zuhr ~12:11, Asr (Hanafi, sun altitude ≈ 15.9°) ~15:32,
      // Maghrib ~17:14, Isha ~18:38. Allow a few minutes of drift.
      expect(_min(d[Prayer.fajr]), inInclusiveRange(5 * 60 + 40, 5 * 60 + 50));
      expect(_min(d[Prayer.sunrise]), inInclusiveRange(7 * 60 + 3, 7 * 60 + 13));
      expect(_min(d[Prayer.dhuhr]), inInclusiveRange(12 * 60 + 8, 12 * 60 + 14));
      expect(_min(d[Prayer.asr]), inInclusiveRange(15 * 60 + 27, 15 * 60 + 37));
      expect(_min(d[Prayer.maghrib]), inInclusiveRange(17 * 60 + 9, 17 * 60 + 19));
      expect(_min(d[Prayer.isha]), inInclusiveRange(18 * 60 + 33, 18 * 60 + 43));
    });

    test('summer days are long and times stay in order', () {
      final d = PrayerTimes.forDay(DateTime(2027, 6, 21), _kalamLat, _kalamLng);
      final order = Prayer.values.map((p) => d[p]).toList();
      for (var i = 1; i < order.length; i++) {
        expect(order[i].isAfter(order[i - 1]), isTrue, reason: '${Prayer.values[i]} after ${Prayer.values[i - 1]}');
      }
      final daylight = d[Prayer.maghrib].difference(d[Prayer.sunrise]).inMinutes;
      expect(daylight, greaterThan(14 * 60));
      expect(d[Prayer.fajr].day, 21);
    });

    test('Hanafi Asr is later than standard Asr', () {
      final day = DateTime(2027, 3, 21);
      final hanafi = PrayerTimes.forDay(day, _isbLat, _isbLng)[Prayer.asr];
      final std = PrayerTimes.forDay(day, _isbLat, _isbLng, const PrayerConfig(asr: AsrMethod.standard))[Prayer.asr];
      expect(hanafi.difference(std).inMinutes, inInclusiveRange(30, 90));
    });

    test('elevation brings sunrise earlier and sunset later', () {
      final day = DateTime(2027, 2, 1);
      final sea = PrayerTimes.forDay(day, _isbLat, _isbLng);
      final hill = PrayerTimes.forDay(day, _isbLat, _isbLng, const PrayerConfig(elevationM: 2500));
      expect(hill[Prayer.sunrise].isBefore(sea[Prayer.sunrise]), isTrue);
      expect(hill[Prayer.maghrib].isAfter(sea[Prayer.maghrib]), isTrue);
    });

    test('nextAfter skips sunrise and ends after Isha', () {
      final d = PrayerTimes.forDay(DateTime(2027, 1, 1), _isbLat, _isbLng);
      expect(d.nextAfter(DateTime(2027, 1, 1, 7, 30)), Prayer.dhuhr);
      expect(d.nextAfter(DateTime(2027, 1, 1, 6, 0)), Prayer.dhuhr); // after Fajr, sunrise is skipped
      expect(d.nextAfter(DateTime(2027, 1, 1, 23, 0)), isNull);
      expect(d.nextAfter(DateTime(2027, 1, 1, 1, 0)), Prayer.fajr);
    });

    test('qibla from Islamabad points west-south-west', () {
      expect(PrayerTimes.qiblaBearing(_isbLat, _isbLng), closeTo(255.8, 1.5));
    });
  });
}
