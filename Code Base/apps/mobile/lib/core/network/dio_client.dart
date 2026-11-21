import 'package:dio/dio.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../config/env.dart';
import '../constants/api_endpoints.dart';
import '../constants/app_constants.dart';
import '../storage/secure_store.dart';
import '../utils/logger.dart';

/// Called when refresh fails → AuthController logs the user out.
final sessionExpiredProvider = StateProvider<int>((_) => 0);

final dioProvider = Provider<Dio>((ref) {
  final options = BaseOptions(
    baseUrl: Env.apiBaseUrl,
    connectTimeout: AppConstants.connectTimeout,
    receiveTimeout: AppConstants.receiveTimeout,
    contentType: 'application/json',
  );
  final dio = Dio(options);
  dio.interceptors.add(AuthInterceptor(ref, dio, Dio(options)));
  if (!Env.isProd) {
    dio.interceptors.add(LogInterceptor(requestBody: false, responseBody: false, logPrint: (o) => AppLogger.d('$o')));
  }
  return dio;
});

/// Adds the bearer token and transparently refreshes it once on 401.
class AuthInterceptor extends QueuedInterceptorsWrapper {
  AuthInterceptor(this._ref, this._dio, this._refreshDio);

  final Ref _ref;
  final Dio _dio;
  final Dio _refreshDio;

  SecureStore get _store => _ref.read(secureStoreProvider);

  @override
  Future<void> onRequest(RequestOptions options, RequestInterceptorHandler handler) async {
    final token = await _store.accessToken;
    if (token != null) options.headers['Authorization'] = 'Bearer $token';
    handler.next(options);
  }

  @override
  Future<void> onError(DioException err, ErrorInterceptorHandler handler) async {
    final isAuthCall = err.requestOptions.path.startsWith('/auth/');
    if (err.response?.statusCode != 401 || isAuthCall || err.requestOptions.extra['retried'] == true) {
      return handler.next(err);
    }
    final refresh = await _store.refreshToken;
    if (refresh == null) return handler.next(err);
    try {
      final res = await _refreshDio.post<Map<String, dynamic>>(ApiEndpoints.refresh, data: {'refresh_token': refresh});
      final data = res.data!;
      await _store.saveTokens(access: data['access_token'] as String, refresh: data['refresh_token'] as String);
      final retry = err.requestOptions
        ..headers['Authorization'] = 'Bearer ${data['access_token']}'
        ..extra['retried'] = true;
      handler.resolve(await _dio.fetch<dynamic>(retry));
    } on DioException catch (e) {
      // Only a rejected refresh token ends the session; no signal must not log the traveller out.
      final status = e.response?.statusCode;
      if (status == 401 || status == 403) {
        await _store.clear();
        _ref.read(sessionExpiredProvider.notifier).state++;
      }
      handler.next(err);
    }
  }
}
