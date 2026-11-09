import 'package:intl/intl.dart';

abstract final class Fmt {
  static final _pkr = NumberFormat.currency(locale: 'en_PK', symbol: 'Rs ', decimalDigits: 0);
  static final _time = DateFormat('h:mm a');
  static final _day = DateFormat('EEE, d MMM');

  static final _dayTab = DateFormat('EEE d');
  static final _date = DateFormat('d MMM');
  static final _clock = DateFormat('HH:mm');

  static String dayTab(DateTime d) => _dayTab.format(d);
  static String date(DateTime d) => _date.format(d);
  static String clock(DateTime t) => _clock.format(t.toLocal());
  static String kilometres(num km) => '${km.round()} km';
  static int wholeKm(int meters) => (meters / 1000).round();

  static String pkr(num v) => _pkr.format(v);
  static String time(DateTime t) => _time.format(t.toLocal());
  static String dayDate(DateTime d) => _day.format(d);

  static String duration(int seconds) {
    final m = (seconds / 60).round();
    if (m < 60) return '$m min';
    final h = m ~/ 60;
    final r = m % 60;
    return r == 0 ? '$h h' : '$h h $r min';
  }

  static String distance(int meters) =>
      meters < 1000 ? '$meters m' : '${(meters / 1000).toStringAsFixed(meters < 10000 ? 1 : 0)} km';

  static String percent(double v) => '${(v * 100).round()}%';

  static const _months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
  static String months(List<int> ms) {
    if (ms.isEmpty || ms.length == 12) return 'All year';
    final sorted = [...ms]..sort();
    return '${_months[sorted.first - 1]} – ${_months[sorted.last - 1]}';
  }
}
