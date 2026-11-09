/// Mirrors backend app/core/enums.py — keep names identical.
enum Pace {
  relaxed('Easy', 'Slow mornings'),
  normal('Balanced', 'Bit of everything'),
  packed('Packed', 'See the most');

  const Pace(this.label, this.hint);
  final String label;
  final String hint;
}

enum BudgetBand {
  low('Low'),
  mid('Medium'),
  high('High');

  const BudgetBand(this.label);
  final String label;
}

enum VehicleType {
  car('car', 'Car'),
  suv4x4('suv_4x4', '4x4 / Jeep'),
  motorbike('motorbike', 'Motorbike'),
  public('public', 'Public transport');

  const VehicleType(this.api, this.label);
  final String api;
  final String label;
}

enum PlaceCategory {
  viewpoint('Viewpoints'),
  lake('Lakes'),
  waterfall('Waterfalls'),
  meadow('Meadows'),
  trail('Trails'),
  heritage('Heritage'),
  religious('Religious'),
  food('Food'),
  market('Markets'),
  park('Parks'),
  adventure('Adventure'),
  other('Other');

  const PlaceCategory(this.label);
  final String label;

  static PlaceCategory parse(String v) =>
      PlaceCategory.values.firstWhere((e) => e.name == v, orElse: () => PlaceCategory.other);
}
