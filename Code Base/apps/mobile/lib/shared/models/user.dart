import '../../core/constants/app_enums.dart';
import 'json.dart';

/// Travel defaults from PUT /users/me/preferences. They pre-fill the plan-trip form.
class UserPreferences {
  const UserPreferences({
    this.pace = Pace.normal,
    this.interests = const {},
    this.budget = BudgetBand.mid,
    this.vehicle = VehicleType.car,
  });

  final Pace pace;
  final Set<PlaceCategory> interests;
  final BudgetBand budget;
  final VehicleType vehicle;

  static const defaultInterests = {PlaceCategory.viewpoint, PlaceCategory.lake, PlaceCategory.waterfall};

  /// What the planner should use: the saved interests, or a sensible default set.
  Set<PlaceCategory> get effectiveInterests => interests.isEmpty ? defaultInterests : interests;

  factory UserPreferences.fromJson(Json j) => UserPreferences(
        pace: Pace.values.asNameMap()[j.strOrNull('pace')] ?? Pace.normal,
        interests: ((j['interests'] as List<dynamic>?) ?? const []).cast<String>().map(PlaceCategory.parse).toSet(),
        budget: BudgetBand.values.asNameMap()[j.strOrNull('budget_band')] ?? BudgetBand.mid,
        vehicle: VehicleType.values.firstWhere((v) => v.api == j.strOrNull('vehicle_type'), orElse: () => VehicleType.car),
      );

  Json toJson() => {
        'pace': pace.name,
        'interests': interests.map((e) => e.name).toList(),
        'budget_band': budget.name,
        'vehicle_type': vehicle.api,
      };
}

/// GET /users/me.
class AppUser {
  const AppUser({
    required this.id,
    required this.email,
    required this.fullName,
    required this.role,
    this.avatarUrl,
    this.homeCity,
    this.preferences = const UserPreferences(),
  });

  final String id, email, fullName, role;
  final String? avatarUrl;
  final String? homeCity;
  final UserPreferences preferences;

  factory AppUser.fromJson(Json j) => AppUser(
        id: j.str('id'),
        email: j.str('email'),
        fullName: j.str('full_name'),
        role: j.str('role'),
        avatarUrl: j.strOrNull('avatar_url'),
        homeCity: j.strOrNull('home_city'),
        preferences: j.objOrNull('preferences') == null
            ? const UserPreferences()
            : UserPreferences.fromJson(j.obj('preferences')),
      );
}
