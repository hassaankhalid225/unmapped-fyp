import 'package:dio/dio.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../shared/models/json.dart';
import 'api_exception.dart';
import 'dio_client.dart';

final apiClientProvider = Provider<ApiClient>((ref) => ApiClient(ref.watch(dioProvider)));

/// Thin wrapper: every repository goes through here so errors are always ApiException.
class ApiClient {
  ApiClient(this._dio);
  final Dio _dio;

  Future<T> _guard<T>(Future<Response<dynamic>> Function() call) async {
    try {
      final res = await call();
      return res.data as T;
    } on DioException catch (e) {
      throw ApiException.fromDio(e);
    }
  }

  Future<T> get<T>(String path, {Json? query}) => _guard(() => _dio.get<dynamic>(path, queryParameters: query));

  /// [timeout] overrides the receive timeout for slow calls (trip planning).
  Future<T> post<T>(String path, {Object? body, Map<String, String>? headers, Duration? timeout}) => _guard(
        () => _dio.post<dynamic>(path, data: body, options: Options(headers: headers, receiveTimeout: timeout)),
      );
  Future<T> put<T>(String path, {Object? body}) => _guard(() => _dio.put<dynamic>(path, data: body));
  Future<T> patch<T>(String path, {Object? body}) => _guard(() => _dio.patch<dynamic>(path, data: body));
  Future<void> delete(String path) => _guard<dynamic>(() => _dio.delete<dynamic>(path));
}
