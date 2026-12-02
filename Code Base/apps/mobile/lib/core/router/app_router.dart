import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../../features/account/presentation/screens/about_screen.dart';
import '../../features/account/presentation/screens/achievements_screen.dart';
import '../../features/account/presentation/screens/album_screen.dart';
import '../../features/account/presentation/screens/edit_profile_screen.dart';
import '../../features/account/presentation/screens/help_screen.dart';
import '../../features/account/presentation/screens/legal_screen.dart';
import '../../features/account/presentation/screens/my_spots_screen.dart';
import '../../features/account/presentation/screens/notifications_screen.dart';
import '../../features/account/presentation/screens/offline_trips_screen.dart';
import '../../features/account/presentation/screens/preferences_screen.dart';
import '../../features/account/presentation/screens/saved_places_screen.dart';
import '../../features/account/presentation/screens/settings_screen.dart';
import '../../features/account/presentation/screens/visited_screen.dart';
import '../../features/auth/presentation/providers/auth_controller.dart';
import '../../features/bookings/presentation/screens/my_bookings_screen.dart';
import '../../features/auth/presentation/screens/forgot_password_screen.dart';
import '../../features/guides/presentation/screens/guide_detail_screen.dart';
import '../../features/guides/presentation/screens/guides_screen.dart';
import '../../features/home/presentation/screens/explore_map_screen.dart';
import '../../features/home/presentation/screens/valley_screen.dart';
import '../../features/places/presentation/screens/nearby_screen.dart';
import '../../features/places/presentation/screens/place_reviews_screen.dart';
import '../../features/trips/presentation/screens/expenses_screen.dart';
import '../../features/trips/presentation/screens/family_live_screen.dart';
import '../../features/trips/presentation/screens/family_share_screen.dart';
import '../../features/trips/presentation/screens/group_trip_screen.dart';
import '../../features/trips/presentation/screens/pick_destination_screen.dart';
import '../../features/trips/presentation/screens/pick_start_screen.dart';
import '../../features/trips/presentation/screens/prayer_times_screen.dart';
import '../../features/trips/presentation/screens/readiness_screen.dart';
import '../../features/trips/presentation/screens/trip_map_screen.dart';
import '../../features/trips/presentation/screens/trip_weather_screen.dart';
import '../../features/auth/presentation/screens/login_screen.dart';
import '../../features/auth/presentation/screens/register_screen.dart';
import '../../features/auth/presentation/screens/splash_screen.dart';
import '../../features/emergency/presentation/screens/emergency_screen.dart';
import '../../features/home/presentation/screens/experience_detail_screen.dart';
import '../../features/home/presentation/screens/explore_screen.dart';
import '../../features/home/presentation/screens/home_screen.dart';
import '../../features/home/presentation/screens/home_shell.dart';
import '../../features/onboarding/presentation/screens/onboarding_screen.dart';
import '../../features/places/presentation/screens/place_detail_screen.dart';
import '../../features/places/presentation/screens/review_screen.dart';
import '../../features/places/presentation/screens/search_screen.dart';
import '../../features/places/presentation/screens/submit_spot_screen.dart';
import '../../features/profile/presentation/screens/profile_screen.dart';
import '../../features/trips/presentation/screens/itinerary_screen.dart';
import '../../features/trips/presentation/screens/my_trips_screen.dart';
import '../../features/trips/presentation/screens/plan_trip_screen.dart';
import '../storage/local_cache.dart';
import '../theme/app_motion.dart';
import 'route_names.dart';

/// Forward navigation: the new page slides in while the old one drifts back.
Widget _axisTransition(BuildContext c, Animation<double> a, Animation<double> b, Widget child) {
  if (MediaQuery.disableAnimationsOf(c)) return child;
  final incoming = CurvedAnimation(parent: a, curve: AppMotion.standard, reverseCurve: AppMotion.exit);
  final behind = CurvedAnimation(parent: b, curve: AppMotion.standard, reverseCurve: AppMotion.exit);
  return SlideTransition(
    position: Tween(begin: Offset.zero, end: const Offset(-AppMotion.pageShiftBehind, 0)).animate(behind),
    child: FadeTransition(
      opacity: Tween<double>(begin: 1, end: AppMotion.pageDimBehind).animate(behind),
      child: SlideTransition(
        position: Tween(begin: const Offset(AppMotion.pageShift, 0), end: Offset.zero).animate(incoming),
        child: FadeTransition(opacity: incoming, child: child),
      ),
    ),
  );
}

/// Task screens (plan, search, forms) rise up from the bottom.
Widget _riseTransition(BuildContext c, Animation<double> a, Animation<double> b, Widget child) {
  if (MediaQuery.disableAnimationsOf(c)) return child;
  final incoming = CurvedAnimation(parent: a, curve: AppMotion.standard, reverseCurve: AppMotion.exit);
  return SlideTransition(
    position: Tween(begin: const Offset(0, AppMotion.riseShift), end: Offset.zero).animate(incoming),
    child: FadeTransition(opacity: incoming, child: child),
  );
}

Widget _fadeTransition(BuildContext c, Animation<double> a, Animation<double> b, Widget child) =>
    FadeTransition(opacity: CurvedAnimation(parent: a, curve: AppMotion.standard), child: child);

Page<void> _page(GoRouterState s, Widget child, RouteTransitionsBuilder builder) => CustomTransitionPage<void>(
      key: s.pageKey,
      child: child,
      transitionDuration: AppMotion.page,
      reverseTransitionDuration: AppMotion.base,
      transitionsBuilder: builder,
    );

final routerProvider = Provider<GoRouter>((ref) {
  final refresh = ValueNotifier<int>(0);
  ref.listen(authControllerProvider, (_, __) => refresh.value++);
  ref.onDispose(refresh.dispose);

  GoRoute fade(String path, Widget child) =>
      GoRoute(path: path, pageBuilder: (_, s) => _page(s, child, _fadeTransition));
  GoRoute rise(String path, Widget child) =>
      GoRoute(path: path, pageBuilder: (_, s) => _page(s, child, _riseTransition));
  GoRoute axis(String path, Widget child) =>
      GoRoute(path: path, pageBuilder: (_, s) => _page(s, child, _axisTransition));
  GoRoute withId(String path, Widget Function(String) build) =>
      GoRoute(path: path, pageBuilder: (_, s) => _page(s, build(s.pathParameters['id']!), _axisTransition));
  GoRoute sub(String path, Widget Function(String) build, RouteTransitionsBuilder transition) =>
      GoRoute(path: path, pageBuilder: (_, s) => _page(s, build(s.pathParameters['id']!), transition));

  return GoRouter(
    initialLocation: Routes.splash,
    refreshListenable: refresh,
    redirect: (context, state) {
      final auth = ref.read(authControllerProvider).status;
      final loc = state.matchedLocation;
      if (auth == AuthStatus.unknown) return loc == Routes.splash ? null : Routes.splash;
      final isPublic = Routes.publicRoutes.contains(loc);
      if (auth == AuthStatus.unauthenticated) {
        if (!ref.read(localCacheProvider).onboardingDone) return loc == Routes.onboarding ? null : Routes.onboarding;
        return Routes.signedOutRoutes.contains(loc) ? null : Routes.login;
      }
      return isPublic ? Routes.home : null;
    },
    routes: [
      fade(Routes.splash, const SplashScreen()),
      fade(Routes.onboarding, const OnboardingScreen()),
      fade(Routes.login, const LoginScreen()),
      fade(Routes.register, const RegisterScreen()),
      StatefulShellRoute.indexedStack(
        pageBuilder: (_, s, shell) => _page(s, HomeShell(shell: shell), _fadeTransition),
        branches: [
          StatefulShellBranch(routes: [GoRoute(path: Routes.home, builder: (_, __) => const HomeScreen())]),
          StatefulShellBranch(routes: [GoRoute(path: Routes.explore, builder: (_, __) => const ExploreScreen())]),
          StatefulShellBranch(routes: [GoRoute(path: Routes.trips, builder: (_, __) => const MyTripsScreen())]),
          StatefulShellBranch(routes: [GoRoute(path: Routes.savedTab, builder: (_, __) => const SavedPlacesScreen())]),
          StatefulShellBranch(routes: [GoRoute(path: Routes.profile, builder: (_, __) => const ProfileScreen())]),
        ],
      ),
      rise(Routes.plan, const PlanTripScreen()),
      rise(Routes.search, const SearchScreen()),
      rise(Routes.submitSpot, const SubmitSpotScreen()),
      rise(Routes.emergency, const EmergencyScreen()),
      fade(Routes.forgot, const ForgotPasswordScreen()),
      fade(Routes.map, const ExploreMapScreen()),
      rise(Routes.notifications, const NotificationsScreen()),
      rise(Routes.pickStart, const PickStartScreen()),
      rise(Routes.pickDestination, const PickDestinationScreen()),
      rise(Routes.editProfile, const EditProfileScreen()),
      rise(Routes.preferences, const PreferencesScreen()),
      axis(Routes.settings, const SettingsScreen()),
      axis(Routes.saved, const SavedPlacesScreen()),
      axis(Routes.visited, const VisitedScreen()),
      axis(Routes.mySpots, const MySpotsScreen()),
      axis(Routes.offlineTrips, const OfflineTripsScreen()),
      axis(Routes.help, const HelpScreen()),
      axis(Routes.about, const AboutScreen()),
      axis(Routes.legal, const LegalScreen()),
      axis(Routes.guides, const GuidesScreen()),
      axis(Routes.album, const AlbumScreen()),
      axis(Routes.bookings, const MyBookingsScreen()),
      axis(Routes.achievements, const AchievementsScreen()),
      withId(Routes.guidePattern, (id) => GuideDetailScreen(guideId: id)),
      withId(Routes.valleyPattern, (id) => ValleyScreen(regionId: id)),
      withId(Routes.experiencePattern, (id) => ExperienceDetailScreen(experienceId: id)),
      GoRoute(
        path: Routes.tripPattern,
        pageBuilder: (_, s) => _page(s, ItineraryScreen(tripId: s.pathParameters['id']!), _axisTransition),
        routes: [
          sub('map', (id) => TripMapScreen(tripId: id), _fadeTransition),
          sub('weather', (id) => TripWeatherScreen(tripId: id), _riseTransition),
          sub('group', (id) => GroupTripScreen(tripId: id), _axisTransition),
          sub('family', (id) => FamilyShareScreen(tripId: id), _riseTransition),
          sub('family/live', (id) => FamilyLiveScreen(tripId: id), _fadeTransition),
          sub('album', (id) => AlbumScreen(tripId: id), _axisTransition),
          sub('expenses', (id) => ExpensesScreen(tripId: id), _axisTransition),
          sub('readiness', (id) => ReadinessScreen(tripId: id), _riseTransition),
          sub('prayer', (id) => PrayerTimesScreen(tripId: id), _riseTransition),
        ],
      ),
      GoRoute(
        path: Routes.placePattern,
        pageBuilder: (_, s) => _page(s, PlaceDetailScreen(placeId: s.pathParameters['id']!), _axisTransition),
        routes: [
          sub('reviews', (id) => PlaceReviewsScreen(placeId: id), _axisTransition),
          sub('nearby', (id) => NearbyScreen(placeId: id), _riseTransition),
          GoRoute(
            path: 'review',
            pageBuilder: (_, s) => _page(
              s,
              ReviewScreen(placeId: s.pathParameters['id']!, placeName: s.uri.queryParameters['name']),
              _riseTransition,
            ),
          ),
        ],
      ),
    ],
  );
});
