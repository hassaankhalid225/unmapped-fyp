/// Route paths in one place. Use `context.go(Routes.trip(id))`.
abstract final class Routes {
  static const splash = '/';
  static const onboarding = '/onboarding';
  static const login = '/login';
  static const register = '/register';

  static const home = '/home';
  static const explore = '/explore';
  static const trips = '/trips';
  static const savedTab = '/saved-tab';
  static const profile = '/profile';

  static String experience(String id) => '/experience/$id';
  static const experiencePattern = '/experience/:id';

  static const plan = '/plan';
  static const search = '/search';
  static const submitSpot = '/submit-spot';
  static const emergency = '/emergency';
  static String trip(String id) => '/trip/$id';
  static const tripPattern = '/trip/:id';
  static String place(String id) => '/place/$id';
  static const placePattern = '/place/:id';
  static String review(String id, String name) => '/place/$id/review?name=${Uri.encodeQueryComponent(name)}';
  static const reviewPattern = '/place/:id/review';

  static const forgot = '/forgot-password';
  static String valley(String slug) => '/valley/$slug';
  static const valleyPattern = '/valley/:id';
  static const map = '/map';
  static const notifications = '/notifications';
  static const pickStart = '/plan/start';
  static const pickDestination = '/plan/destination';
  static String reviews(String id) => '/place/$id/reviews';
  static String nearby(String id) => '/place/$id/nearby';
  static String tripMap(String id) => '/trip/$id/map';
  static String tripWeather(String id) => '/trip/$id/weather';
  static String tripGroup(String id) => '/trip/$id/group';
  static String tripFamily(String id) => '/trip/$id/family';
  static String tripFamilyLive(String id) => '/trip/$id/family/live';
  static const editProfile = '/profile/edit';
  static const preferences = '/profile/preferences';
  static const settings = '/settings';
  static const saved = '/saved';
  static const visited = '/visited';
  static const mySpots = '/my-spots';
  static const offlineTrips = '/offline-trips';
  static const help = '/help';
  static const about = '/about';
  static const legal = '/legal';
  static const guides = '/guides';
  static String guide(String id) => '/guides/$id';
  static const guidePattern = '/guides/:id';
  static const album = '/album';
  static const bookings = '/bookings';
  static String tripAlbum(String id) => '/trip/$id/album';
  static String tripExpenses(String id) => '/trip/$id/expenses';
  static String tripReadiness(String id) => '/trip/$id/readiness';
  static String tripPrayer(String id) => '/trip/$id/prayer';
  static const achievements = '/achievements';

  static const publicRoutes = {splash, onboarding, login, register, forgot};
  static const signedOutRoutes = {login, register, forgot};
}
