import 'dart:math' as math;

/// On-device salah times. No network, so it works in valleys with no signal.
///
/// Astronomy follows the public-domain PrayTimes.org algorithm. Defaults are the ones used
/// across Pakistan: University of Islamic Sciences, Karachi (Fajr and Isha at 18°), Hanafi Asr
/// (shadow = 2x), Pakistan Standard Time (UTC+5, no daylight saving).
enum AsrMethod {
  hanafi(2),
  standard(1);

  const AsrMethod(this.shadowFactor);
  final int shadowFactor;
}

enum Prayer { fajr, sunrise, dhuhr, asr, maghrib, isha }

class PrayerConfig {
  const PrayerConfig({
    this.fajrAngle = 18,
    this.ishaAngle = 18,
    this.asr = AsrMethod.hanafi,
    this.utcOffsetHours = 5,
    this.elevationM = 0,
  });

  final double fajrAngle;
  final double ishaAngle;
  final AsrMethod asr;
  final double utcOffsetHours;

  /// Higher ground sees the sun earlier and later. Hill stations sit at 2000 m or more.
  final double elevationM;

  static const pakistan = PrayerConfig();
}

class PrayerDay {
  const PrayerDay(this.date, this.times);
  final DateTime date;

  /// Wall-clock local times (PKT) for [date].
  final Map<Prayer, DateTime> times;

  DateTime operator [](Prayer p) => times[p]!;

  /// The next prayer after [now] on this day (sunrise is not a prayer), or null after Isha.
  Prayer? nextAfter(DateTime now) {
    for (final p in Prayer.values) {
      if (p == Prayer.sunrise) continue;
      if (times[p]!.isAfter(now)) return p;
    }
    return null;
  }
}

abstract final class PrayerTimes {
  static const kaabaLat = 21.4225;
  static const kaabaLng = 39.8262;

  static double _rad(double d) => d * math.pi / 180;
  static double _deg(double r) => r * 180 / math.pi;
  static double _fix(double a, double b) {
    final r = a - b * (a / b).floorToDouble();
    return r < 0 ? r + b : r;
  }

  static double _fixAngle(double a) => _fix(a, 360);
  static double _fixHour(double h) => _fix(h, 24);
  static double _sin(double d) => math.sin(_rad(d));
  static double _cos(double d) => math.cos(_rad(d));
  static double _tan(double d) => math.tan(_rad(d));
  static double _asin(double x) => _deg(math.asin(x));
  static double _acos(double x) => _deg(math.acos(x.clamp(-1.0, 1.0)));
  static double _atan2(double y, double x) => _deg(math.atan2(y, x));
  static double _acot(double x) => _deg(math.atan(1 / x));

  static double _julian(int y, int m, int d) {
    if (m <= 2) {
      y -= 1;
      m += 12;
    }
    final a = (y / 100).floor();
    final b = 2 - a + (a / 4).floor();
    return (365.25 * (y + 4716)).floorToDouble() + (30.6001 * (m + 1)).floorToDouble() + d + b - 1524.5;
  }

  /// (declination°, equation of time in hours) for a Julian date.
  static (double, double) _sun(double jd) {
    final d = jd - 2451545.0;
    final g = _fixAngle(357.529 + 0.98560028 * d);
    final q = _fixAngle(280.459 + 0.98564736 * d);
    final l = _fixAngle(q + 1.915 * _sin(g) + 0.020 * _sin(2 * g));
    final e = 23.439 - 0.00000036 * d;
    final ra = _atan2(_cos(e) * _sin(l), _cos(l)) / 15;
    final eqt = q / 15 - _fixHour(ra);
    final decl = _asin(_sin(e) * _sin(l));
    return (decl, eqt);
  }

  /// Prayer times for [date] (only the calendar day is used) at [lat], [lng].
  static PrayerDay forDay(DateTime date, double lat, double lng, [PrayerConfig cfg = PrayerConfig.pakistan]) {
    final jDate = _julian(date.year, date.month, date.day) - lng / (15 * 24);

    double midDay(double t) => _fixHour(12 - _sun(jDate + t).$2);
    double angleTime(double angle, double t, {bool ccw = false}) {
      final decl = _sun(jDate + t).$1;
      final noon = midDay(t);
      final h = _acos((-_sin(angle) - _sin(decl) * _sin(lat)) / (_cos(decl) * _cos(lat))) / 15;
      return noon + (ccw ? -h : h);
    }

    double asrTime(int factor, double t) {
      final decl = _sun(jDate + t).$1;
      return angleTime(-_acot(factor + _tan((lat - decl).abs())), t);
    }

    final riseSet = 0.833 + 0.0347 * math.sqrt(math.max(0, cfg.elevationM));
    // Two passes: first with rough guesses, then refined around the first answers.
    var t = <Prayer, double>{
      Prayer.fajr: 5,
      Prayer.sunrise: 6,
      Prayer.dhuhr: 12,
      Prayer.asr: 13,
      Prayer.maghrib: 18,
      Prayer.isha: 18,
    };
    for (var pass = 0; pass < 2; pass++) {
      final p = t.map((k, v) => MapEntry(k, v / 24));
      t = {
        Prayer.fajr: angleTime(cfg.fajrAngle, p[Prayer.fajr]!, ccw: true),
        Prayer.sunrise: angleTime(riseSet, p[Prayer.sunrise]!, ccw: true),
        Prayer.dhuhr: midDay(p[Prayer.dhuhr]!),
        Prayer.asr: asrTime(cfg.asr.shadowFactor, p[Prayer.asr]!),
        Prayer.maghrib: angleTime(riseSet, p[Prayer.maghrib]!),
        Prayer.isha: angleTime(cfg.ishaAngle, p[Prayer.isha]!),
      };
    }

    final shift = cfg.utcOffsetHours - lng / 15;
    final base = DateTime(date.year, date.month, date.day);
    return PrayerDay(
      base,
      t.map((k, hours) {
        final minutes = ((hours + shift) * 60).round();
        return MapEntry(k, base.add(Duration(minutes: minutes)));
      }),
    );
  }

  /// Compass bearing to the Kaaba in degrees from true north (great-circle).
  static double qiblaBearing(double lat, double lng) {
    final dLng = _rad(kaabaLng - lng);
    final phi1 = _rad(lat);
    final phi2 = _rad(kaabaLat);
    final y = math.sin(dLng);
    final x = math.cos(phi1) * math.tan(phi2) - math.sin(phi1) * math.cos(dLng);
    return _fixAngle(_deg(math.atan2(y, x)));
  }
}
