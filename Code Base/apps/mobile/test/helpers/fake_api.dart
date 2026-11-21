import 'dart:convert';
import 'dart:io';
import 'dart:typed_data';

import 'package:dio/dio.dart';
import 'package:flutter_secure_storage/flutter_secure_storage.dart';
import 'package:hive_ce/hive.dart';
import 'package:unmapped/core/network/api_client.dart';
import 'package:unmapped/core/storage/local_cache.dart';
import 'package:unmapped/core/storage/secure_store.dart';

/// A recorded request.
typedef Call = ({String method, String path, Object? body, Map<String, dynamic> headers, Map<String, dynamic> query});

/// Routes "METHOD /path" to canned JSON. Set [offline] to simulate no network.
class FakeAdapter implements HttpClientAdapter {
  final routes = <String, (int, Object?)>{};
  final calls = <Call>[];
  bool offline = false;

  void on(String method, String path, Object? json, {int status = 200}) => routes['$method $path'] = (status, json);

  @override
  Future<ResponseBody> fetch(RequestOptions o, Stream<Uint8List>? requestStream, Future<void>? cancelFuture) async {
    calls.add((method: o.method, path: o.path, body: o.data, headers: o.headers, query: o.queryParameters));
    if (offline) {
      throw DioException(requestOptions: o, type: DioExceptionType.connectionError, error: const SocketException('offline'));
    }
    final hit = routes['${o.method} ${o.path}'];
    final (status, json) = hit ?? (404, {'detail': 'Not Found', 'code': 'not_found'});
    return ResponseBody.fromString(
      json == null ? '' : jsonEncode(json),
      status,
      headers: {
        Headers.contentTypeHeader: [Headers.jsonContentType],
      },
    );
  }

  @override
  void close({bool force = false}) {}
}

ApiClient fakeClient(FakeAdapter adapter) =>
    ApiClient(Dio(BaseOptions(baseUrl: 'https://api.test/api/v1'))..httpClientAdapter = adapter);

/// Opens real Hive boxes in a temp folder.
Future<Directory> initTestCache() async {
  final dir = await Directory.systemTemp.createTemp('unmapped_test');
  await LocalCache.init(path: dir.path);
  return dir;
}

Future<void> closeTestCache(Directory dir) async {
  await Hive.close();
  await dir.delete(recursive: true);
}

/// In-memory token store.
class MemorySecureStore extends SecureStore {
  MemorySecureStore() : super(const FlutterSecureStorage());
  String? _access, _refresh;

  @override
  Future<String?> get accessToken async => _access;
  @override
  Future<String?> get refreshToken async => _refresh;
  @override
  Future<void> saveTokens({required String access, required String refresh}) async {
    _access = access;
    _refresh = refresh;
  }

  @override
  Future<void> clear() async => _access = _refresh = null;
}
