/// Tiny JSON helpers so models stay codegen-free and null-safe.
typedef Json = Map<String, dynamic>;

extension JsonX on Json {
  String str(String k) => this[k] as String;
  String? strOrNull(String k) => this[k] as String?;
  int integer(String k, [int fallback = 0]) => (this[k] as num?)?.toInt() ?? fallback;
  double dbl(String k, [double fallback = 0]) => (this[k] as num?)?.toDouble() ?? fallback;
  double? dblOrNull(String k) => (this[k] as num?)?.toDouble();
  bool boolean(String k, [bool fallback = false]) => this[k] as bool? ?? fallback;
  Json obj(String k) => this[k] as Json;
  Json? objOrNull(String k) => this[k] as Json?;
  List<T> list<T>(String k, T Function(Json) f) =>
      ((this[k] as List<dynamic>?) ?? const []).cast<Json>().map(f).toList(growable: false);
  DateTime date(String k) => DateTime.parse(str(k));
  DateTime? dateOrNull(String k) => this[k] == null ? null : DateTime.parse(str(k));
  List<String> strings(String k) => ((this[k] as List<dynamic>?) ?? const []).map((e) => e.toString()).toList();
}
