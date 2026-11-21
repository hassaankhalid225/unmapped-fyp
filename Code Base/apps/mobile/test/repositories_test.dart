import 'dart:convert';
import 'dart:io';

import 'package:flutter_test/flutter_test.dart';
import 'package:google_sign_in/google_sign_in.dart';
import 'package:unmapped/core/constants/app_enums.dart';
import 'package:unmapped/core/constants/storage_keys.dart';
import 'package:unmapped/core/network/api_exception.dart';
import 'package:unmapped/core/storage/local_cache.dart';
import 'package:unmapped/features/auth/data/auth_repository.dart';
import 'package:unmapped/features/bookings/data/bookings_repository.dart';
import 'package:unmapped/features/home/data/experiences_repository.dart';
import 'package:unmapped/features/places/data/places_repository.dart';
import 'package:unmapped/features/trips/data/trip_models.dart';
import 'package:unmapped/features/trips/data/trips_repository.dart';

import 'helpers/fake_api.dart';

Map<String, dynamic> fixture(String name) =>
    jsonDecode(File('test/fixtures/$name').readAsStringSync()) as Map<String, dynamic>;

const _user = {
  'id': 'u1',
  'email': 'a@b.pk',
  'full_name': 'Ayesha Khan',
  'role': 'traveller',
  'home_city': 'Lahore',
  'preferences': {'pace': 'packed', 'interests': ['lake'], 'budget_band': 'low', 'vehicle_type': 'suv_4x4'},
};
const _tokens = {'access_token': 'A', 'refresh_token': 'R', 'token_type': 'bearer', 'expires_in': 900};

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();
  late Directory dir;
  late FakeAdapter api;
  late LocalCache cache;

  setUp(() async {
    dir = await initTestCache();
    api = FakeAdapter();
    cache = LocalCache();
  });

  tearDown(() => closeTestCache(dir));

  group('AuthRepository', () {
    late MemorySecureStore tokens;
    late AuthRepository repo;

    setUp(() {
      tokens = MemorySecureStore();
      repo = AuthRepository(fakeClient(api), tokens, cache, GoogleSignIn());
    });

    test('login stores tokens and loads the profile with preferences', () async {
      api
        ..on('POST', '/auth/login', _tokens)
        ..on('GET', '/users/me', _user);
      final user = await repo.login('a@b.pk', 'secret123');
      expect(user.fullName, 'Ayesha Khan');
      expect(user.preferences.vehicle.api, 'suv_4x4');
      expect(await tokens.accessToken, 'A');
      expect(api.calls.first.body, {'email': 'a@b.pk', 'password': 'secret123'});
    });

    test('restore uses the cached profile when offline', () async {
      api
        ..on('POST', '/auth/login', _tokens)
        ..on('GET', '/users/me', _user);
      await repo.login('a@b.pk', 'secret123');
      api.offline = true;
      final user = await repo.restore();
      expect(user?.id, 'u1');
    });

    test('restore without tokens is signed out', () async {
      expect(await repo.restore(), isNull);
    });

    test('logout revokes the refresh token and clears account data', () async {
      api
        ..on('POST', '/auth/login', _tokens)
        ..on('GET', '/users/me', _user)
        ..on('POST', '/auth/logout', null, status: 204);
      await repo.login('a@b.pk', 'secret123');
      await cache.saveTrip('t1', {'trip': fixture('trip.json')});
      await repo.logout();
      expect(api.calls.any((c) => c.path == '/auth/logout' && (c.body as Map)['refresh_token'] == 'R'), isTrue);
      expect(await tokens.accessToken, isNull);
      expect(cache.readJson(StorageKeys.cacheMe), isNull);
    });

    test('server error message reaches the UI', () async {
      api.on('POST', '/auth/login', {'detail': 'Invalid email or password', 'code': 'bad_credentials'}, status: 401);
      expect(
        () => repo.login('a@b.pk', 'nope12345'),
        throwsA(isA<ApiException>().having((e) => e.message, 'message', 'Invalid email or password')),
      );
    });
  });

  group('PlacesRepository', () {
    late PlacesRepository repo;
    setUp(() => repo = PlacesRepository(fakeClient(api), cache));

    test('search parses a page and serves it from cache offline', () async {
      api.on('GET', '/places', {
        'items': [fixture('place.json')],
        'next_cursor': null,
      });
      final first = await repo.search(q: 'lake', hidden: true, limit: 10);
      expect(first, hasLength(1));
      expect(api.calls.single.query, {'limit': 10, 'q': 'lake', 'hidden': true});
      api.offline = true;
      final again = await repo.search(q: 'lake', hidden: true, limit: 10);
      expect(again.single.id, first.single.id);
    });

    test('offline with nothing cached throws an offline ApiException', () async {
      api.offline = true;
      expect(() => repo.regions(), throwsA(isA<ApiException>().having((e) => e.isOffline, 'offline', true)));
    });

    test('check-in offline goes to the sync queue and is flushed later', () async {
      api.offline = true;
      final result = await repo.checkIn('p1', lat: 34.8, lng: 72.4);
      expect(result, WriteResult.queued);
      expect(repo.pendingCount, 1);

      api
        ..offline = false
        ..on('POST', '/places/p1/checkins', {'id': 'c1', 'place_id': 'p1', 'distance_m': 12.0}, status: 201);
      expect(await repo.flushQueue(), 1);
      expect(repo.pendingCount, 0);
      final sent = api.calls.last;
      expect(sent.body, {'lat': 34.8, 'lng': 72.4});
      expect(sent.headers['Idempotency-Key'], isNotEmpty);
    });

    test('a queued job the server rejects is dropped, not retried forever', () async {
      api.offline = true;
      await repo.review('p1', rating: 5, body: 'Lovely');
      api
        ..offline = false
        ..on('POST', '/places/p1/reviews', {'detail': 'Already reviewed'}, status: 409);
      expect(await repo.flushQueue(), 0);
      expect(repo.pendingCount, 0);
    });

    test('reviews merge server page with queued ones', () async {
      api.offline = true;
      await repo.review('p1', rating: 4, body: 'Queued');
      api
        ..offline = false
        ..on('GET', '/places/p1/reviews', {
          'items': [
            {'id': 'r1', 'place_id': 'p1', 'rating': 5, 'body': 'Great', 'author_id': 'h', 'author_name': 'Ali'},
          ],
          'next_cursor': null,
        });
      final reviews = await repo.reviews('p1');
      expect(reviews.map((r) => r.pending), [true, false]);
      expect(reviews.last.authorName, 'Ali');
    });
  });

  group('TripsRepository', () {
    late TripsRepository repo;
    setUp(() => repo = TripsRepository(fakeClient(api), cache));

    test('create posts the request; the server builds the itinerary', () async {
      api.on('POST', '/trips', fixture('trip.json'), status: 201);
      final trip = await repo.create(
        TripRequest(
          regionSlug: 'swat-malam-jabba',
          startLat: 33.6,
          startLng: 73.0,
          startLabel: 'Islamabad',
          startDate: DateTime(2027, 6, 12),
          days: 3,
          pace: Pace.normal,
          interests: const {PlaceCategory.lake},
          budget: BudgetBand.mid,
          vehicle: VehicleType.car,
        ),
      );
      expect(trip.itinerary, hasLength(3));
      expect((api.calls.single.body! as Map)['region_slug'], 'swat-malam-jabba');
    });

    test('a downloaded trip opens with no network', () async {
      final tripJson = fixture('trip.json');
      final id = tripJson['id'] as String;
      api.on('GET', '/trips/$id/offline-bundle', {
        'trip': tripJson,
        'tile_bbox': [72.0, 34.5, 73.0, 35.2],
        'tile_zoom': [8, 15],
        'emergency_contacts': [
          {'name': 'Rescue 1122', 'number': '1122'},
        ],
        'generated_at': '2026-11-20T10:00:00Z',
      });
      final bundle = await repo.downloadOffline(id);
      expect(bundle.emergencyContacts.single, ('Rescue 1122', '1122'));
      expect(repo.isOffline(id), isTrue);

      api.offline = true;
      final trip = await repo.get(id);
      expect(trip.id, id);
      final list = await repo.list();
      expect(list.single.id, id);
    });
  });

  group('Bookings & experiences', () {
    test('booking body targets the experience', () async {
      api.on('POST', '/bookings', {
        'id': 'b1',
        'booking_code': 'UNM-1234',
        'user_id': 'u1',
        'region_id': 'r1',
        'booking_type': 'experience',
        'experience_id': 'e1',
        'start_date': '2027-01-02',
        'guests': 2,
        'days': 3,
        'total_pkr': 49998,
        'commission_pkr': 5000,
        'status': 'pending',
        'created_at': '2026-11-20T10:00:00Z',
      }, status: 201);
      final b = await BookingsRepository(fakeClient(api), cache)
          .book(type: BookingType.experience, targetId: 'e1', startDate: DateTime(2027, 1, 2), guests: 2, days: 3);
      expect(b.code, 'UNM-1234');
      expect(b.canCancel, isTrue);
      expect(api.calls.single.body, {
        'booking_type': 'experience',
        'experience_id': 'e1',
        'start_date': '2027-01-02',
        'guests': 2,
        'days': 3,
      });
    });

    test('experiences get region labels and a bundled scene', () async {
      api.on('GET', '/experiences', [
        {
          'id': 'e1',
          'region_id': 'r1',
          'slug': 'swat-lakes',
          'title': 'Swat Lakes',
          'duration_days': 3,
          'price_pkr': 24999,
          'rating': 4.9,
          'review_count': 64,
          'category': 'Valleys',
          'inclusions': ['Breakfast'],
          'highlights': ['Hidden ridge'],
          'is_featured': true,
        },
      ]);
      final list = await ExperiencesRepository(fakeClient(api), cache).list([
        const Region(id: 'r1', slug: 'swat-malam-jabba', name: 'Swat & Malam Jabba', centerLat: 34.8, centerLng: 72.4),
      ]);
      expect(list.single.location, 'Swat');
      expect(list.single.isHiddenGem, isTrue);
      expect(list.single.nights, 2);
    });
  });
}
