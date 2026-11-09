import 'package:dio/dio.dart';

import '../constants/app_strings.dart';

/// Normalised error from the API's problem+json body.
class ApiException implements Exception {
  const ApiException(this.message, {this.code, this.statusCode});

  final String message;
  final String? code;
  final int? statusCode;

  bool get isOffline => code == 'offline';
  bool get isUnauthorized => statusCode == 401;

  factory ApiException.fromDio(DioException e) {
    if (e.type == DioExceptionType.connectionError ||
        e.type == DioExceptionType.connectionTimeout ||
        e.type == DioExceptionType.receiveTimeout) {
      return const ApiException(AppStrings.noInternet, code: 'offline');
    }
    final data = e.response?.data;
    if (data is Map<String, dynamic>) {
      return ApiException(
        (data['detail'] ?? AppStrings.somethingWrong).toString(),
        code: data['code'] as String?,
        statusCode: e.response?.statusCode,
      );
    }
    return ApiException(AppStrings.somethingWrong, statusCode: e.response?.statusCode);
  }

  @override
  String toString() => message;
}
