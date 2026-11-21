import 'package:dio/dio.dart';

import '../constants/app_strings.dart';

/// Normalised error from the API's problem+json body.
class ApiException implements Exception {
  const ApiException(this.message, {this.code, this.statusCode});

  final String message;
  final String? code;
  final int? statusCode;

  static const offlineCode = 'offline';

  bool get isOffline => code == offlineCode;
  bool get isUnauthorized => statusCode == 401;
  bool get isNotFound => statusCode == 404 || statusCode == 405;
  bool get isServerError => (statusCode ?? 0) >= 500;

  /// True when cached data is a reasonable answer (no signal, or the server is down).
  bool get canUseCache => isOffline || isServerError;

  factory ApiException.fromDio(DioException e) {
    final noNetwork = switch (e.type) {
      DioExceptionType.connectionError ||
      DioExceptionType.connectionTimeout ||
      DioExceptionType.sendTimeout ||
      DioExceptionType.receiveTimeout =>
        true,
      DioExceptionType.unknown => e.response == null,
      _ => false,
    };
    if (noNetwork) return const ApiException(AppStrings.noInternet, code: offlineCode);
    final data = e.response?.data;
    if (data is Map<String, dynamic>) {
      return ApiException(
        _detail(data['detail']) ?? AppStrings.somethingWrong,
        code: data['code'] as String?,
        statusCode: e.response?.statusCode,
      );
    }
    return ApiException(AppStrings.somethingWrong, statusCode: e.response?.statusCode);
  }

  /// FastAPI sends either a string or a list of {msg} objects.
  static String? _detail(Object? d) => switch (d) {
        final String s => s,
        final List<dynamic> l when l.isNotEmpty && l.first is Map => (l.first as Map)['msg']?.toString(),
        _ => null,
      };

  @override
  String toString() => message;
}
