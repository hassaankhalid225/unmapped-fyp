import '../../../core/constants/asset_paths.dart';

class TourStop {
  const TourStop({
    required this.time,
    required this.title,
    required this.description,
    this.isHidden = false,
  });

  final String time;
  final String title;
  final String description;
  final bool isHidden;
}

class DayPlan {
  const DayPlan({
    required this.dayNumber,
    required this.title,
    required this.stops,
  });

  final int dayNumber;
  final String title;
  final List<TourStop> stops;
}

class ExperienceItem {
  const ExperienceItem({
    required this.id,
    required this.title,
    required this.location,
    required this.province,
    required this.subtitle,
    required this.days,
    required this.nights,
    required this.pricePkr,
    required this.rating,
    required this.reviewsCount,
    required this.category,
    required this.heroAsset,
    this.photoUrl,
    this.isRecommended = false,
    this.isHiddenGem = false,
    required this.aboutText,
    this.resortName = 'Pine Crest Resort',
    this.resortNights = 4,
    this.meals = 'Daily Traditional Breakfast',
    this.transfers = '4x4 Mountain Jeep',
    this.guide = 'Certified Local Scout',
    required this.itineraryDays,
    required this.inclusions,
    required this.exclusions,
  });

  final String id;
  final String title;
  final String location;
  final String province;
  final String subtitle;
  final int days;
  final int nights;
  final int pricePkr;
  final double rating;
  final int reviewsCount;
  final String category;
  final String heroAsset;
  final String? photoUrl;
  final bool isRecommended;
  final bool isHiddenGem;
  final String aboutText;
  final String resortName;
  final int resortNights;
  final String meals;
  final String transfers;
  final String guide;
  final List<DayPlan> itineraryDays;
  final List<String> inclusions;
  final List<String> exclusions;
}

abstract final class ExperiencesData {
  static const List<ExperienceItem> all = [
    ExperienceItem(
      id: 'swat-escape',
      title: 'Swat Valley Escape',
      location: 'Swat Valley',
      province: 'Khyber Pakhtunkhwa',
      subtitle: "Nature's masterpiece & ancient heritage",
      days: 5,
      nights: 4,
      pricePkr: 24999,
      rating: 4.9,
      reviewsCount: 1240,
      category: 'Valleys',
      heroAsset: AssetPaths.sceneKalam,
      photoUrl: 'https://thumb.wikimedia.org/wikipedia/commons/thumb/c/cc/Malam_Jaba%2C_Swat%2C_Pakistan.JPG/960px-Malam_Jaba%2C_Swat%2C_Pakistan.JPG',
      isRecommended: true,
      isHiddenGem: true,
      aboutText:
          'Experience the magic of Swat Valley with stunning mountain vistas, pine forests, pristine glacial streams, and ancient Buddhist heritage. Includes exclusive verified hidden viewpoints and waterfalls that Google Maps does not know about.',
      resortName: 'Swat Serena & Kalam Pine',
      resortNights: 4,
      meals: 'Breakfast & Tea Daily',
      transfers: '4x4 Jeep Included',
      guide: 'Local Certified Scout',
      itineraryDays: [
        DayPlan(
          dayNumber: 1,
          title: 'Arrival in Swat & Heritage Tour',
          stops: [
            TourStop(time: '08:00 AM', title: 'Depart from Islamabad', description: 'Scenic drive along the Swat Motorway via Katlang.'),
            TourStop(time: '12:30 PM', title: 'Swat Museum & Butkara Stupa', description: 'Explore 2,000-year-old Gandharan Buddhist relics.'),
            TourStop(time: '04:00 PM', title: 'Fizagat Riverside Stroll', description: 'Relax by the emerald Swat River and check in to hotel.'),
          ],
        ),
        DayPlan(
          dayNumber: 2,
          title: 'Malam Jabba Alpine Ridge',
          stops: [
            TourStop(time: '09:00 AM', title: 'Malam Jabba Ski Resort', description: 'Chairlift ride and zipline across snow-capped pine peaks.'),
            TourStop(time: '02:00 PM', title: 'Zero Point Secret Ridge', description: 'Secluded pine clearing only accessible via foot trail.', isHidden: true),
            TourStop(time: '05:30 PM', title: 'Sunset over Karakoram foothills', description: 'Panoramic photography point above the cloudline.'),
          ],
        ),
        DayPlan(
          dayNumber: 3,
          title: 'Kalam & Ushu Forest Jeep Trail',
          stops: [
            TourStop(time: '08:30 AM', title: 'Drive to Kalam Valley', description: 'Ascend through the roaring Swat river gorges.'),
            TourStop(time: '01:00 PM', title: 'Ushu Pine Forest Safari', description: 'Dense deodar canopy with towering glacier views.'),
            TourStop(time: '03:30 PM', title: 'Matiltan Hidden Glacier Stream', description: 'Pristine unmapped natural spring stream.', isHidden: true),
          ],
        ),
        DayPlan(
          dayNumber: 4,
          title: 'Mahodand & Saifullah Glacial Lakes',
          stops: [
            TourStop(time: '09:00 AM', title: 'Mahodand Lake Excursion', description: 'Boating on crystal turquoise glacial waters.'),
            TourStop(time: '01:30 PM', title: 'Saifullah Lake Wilderness', description: 'Quiet alpine lake bordered by wildflowers.'),
            TourStop(time: '04:00 PM', title: 'Shingrai Hidden Cascade', description: 'Fresh trout lunch and secluded waterfall.', isHidden: true),
          ],
        ),
        DayPlan(
          dayNumber: 5,
          title: 'Craft Bazaars & Return Journey',
          stops: [
            TourStop(time: '10:00 AM', title: 'Mingora Handicraft Bazaar', description: 'Handwoven Swati shawls, dried fruit, and local honey.'),
            TourStop(time: '02:00 PM', title: 'Return Journey via M-16', description: 'Safe return with memories that stay with you forever.'),
          ],
        ),
      ],
      inclusions: [
        '4 Nights Stay at curated mountain resorts',
        'Dedicated 4x4 Mountain Jeep with licensed driver',
        'Certified local mountain scout & safety guide',
        'Daily traditional breakfast & refreshment stops',
        'All toll taxes, parking fees, and entry permits',
        'Real-time automated hazard & weather alerts',
      ],
      exclusions: [
        'Personal shopping and souvenir expenses',
        'Lunch and dinner unless specified',
        'Personal trekking gear or adventure sports tickets',
      ],
    ),
    ExperienceItem(
      id: 'malam-jabba-ridge',
      title: 'Malam Jabba Ski & Alpine Ridge',
      location: 'Malam Jabba, Swat',
      province: 'Khyber Pakhtunkhwa',
      subtitle: 'Snow peaks, alpine air & high ridge views',
      days: 3,
      nights: 2,
      pricePkr: 18500,
      rating: 4.8,
      reviewsCount: 890,
      category: 'Adventure',
      heroAsset: AssetPaths.sceneKalam,
      photoUrl: 'https://thumb.wikimedia.org/wikipedia/commons/thumb/c/cc/Malam_Jaba%2C_Swat%2C_Pakistan.JPG/960px-Malam_Jaba%2C_Swat%2C_Pakistan.JPG',
      isRecommended: true,
      isHiddenGem: true,
      aboutText:
          'Ascend to 9,000 feet at Malam Jabba, Pakistan’s premier ski hill and summer ridge haven. Enjoy panoramic chairlift rides, pine trail walks, and secret ridge viewpoints overlooking the Hindu Kush peaks.',
      resortName: 'Malam Jabba Heights',
      resortNights: 2,
      meals: 'Daily Breakfast',
      transfers: '4x4 SUV',
      guide: 'Ski & Trek Instructor',
      itineraryDays: [
        DayPlan(
          dayNumber: 1,
          title: 'Ascent to Malam Jabba',
          stops: [
            TourStop(time: '07:30 AM', title: 'Islamabad to Swat Valley', description: 'Smooth motorway journey into the mountains.'),
            TourStop(time: '01:30 PM', title: 'Resort Check-in & Hot Tea', description: 'Warm kehwa overlooking the pine valley.'),
            TourStop(time: '04:00 PM', title: 'Resort Alpine Chairlift', description: 'Ride to the upper peak at 9,200 ft.'),
          ],
        ),
        DayPlan(
          dayNumber: 2,
          title: 'Ridge Trek & Secret Zero Point',
          stops: [
            TourStop(time: '09:00 AM', title: 'Zero Point Hidden Trail', description: 'Exclusive ridge trail kept away from crowds.', isHidden: true),
            TourStop(time: '01:00 PM', title: 'Alpine Meadow Picnic', description: 'Fresh mountain honey and chapli kebabs.'),
            TourStop(time: '05:00 PM', title: 'Sunset Fireside Evening', description: 'Fireside stargazing with unpolluted dark skies.'),
          ],
        ),
        DayPlan(
          dayNumber: 3,
          title: 'Return Descent & Valley Sights',
          stops: [
            TourStop(time: '10:00 AM', title: 'Spinghar Viewpoint', description: 'Final mountain panoramas before descent.'),
            TourStop(time: '03:00 PM', title: 'Return to Islamabad', description: 'Comfortable motorway drive back home.'),
          ],
        ),
      ],
      inclusions: [
        '2 Nights luxury stay at mountain lodge',
        'Private 4x4 transfer throughout the trip',
        'Chairlift access passes',
        'Daily breakfast & hot mountain tea',
      ],
      exclusions: [
        'Ski equipment rental & instructor fees',
        'Personal expenses and room service',
      ],
    ),
    ExperienceItem(
      id: 'kalam-mahodand',
      title: 'Kalam & Mahodand Glacial Trail',
      location: 'Kalam Valley',
      province: 'Khyber Pakhtunkhwa',
      subtitle: 'Glacial lakes, roaring waterfalls & pines',
      days: 4,
      nights: 3,
      pricePkr: 28000,
      rating: 4.9,
      reviewsCount: 1100,
      category: 'Hidden Gems',
      heroAsset: AssetPaths.sceneLake,
      photoUrl: 'https://thumb.wikimedia.org/wikipedia/commons/thumb/c/c5/Park_in_Swat_Valley_Pakistan.jpg/960px-Park_in_Swat_Valley_Pakistan.jpg',
      isRecommended: true,
      isHiddenGem: true,
      aboutText:
          'Journey deep into Upper Swat where glaciers feed sparkling turquoise waters. From Ushu forest to the serene banks of Mahodand and the secret cascades of Shingrai, this trip is pure mountain bliss.',
      resortName: 'Kalam Riverside Retreat',
      resortNights: 3,
      meals: 'Breakfast & Trout Dinner',
      transfers: 'Willys 4x4 Mountain Jeep',
      guide: 'Kalam Local Expert',
      itineraryDays: [
        DayPlan(
          dayNumber: 1,
          title: 'Journey to Kalam',
          stops: [
            TourStop(time: '08:00 AM', title: 'Depart Islamabad', description: 'Drive along Swat Expressway and through Madyan.'),
            TourStop(time: '03:00 PM', title: 'Check in at Kalam Riverside', description: 'Rooms overlooking the roaring Swat River.'),
          ],
        ),
        DayPlan(
          dayNumber: 2,
          title: 'Mahodand & Saifullah Lakes',
          stops: [
            TourStop(time: '09:00 AM', title: 'Ushu Pine Forest Drive', description: 'Ancient pine forest canopy.'),
            TourStop(time: '12:00 PM', title: 'Mahodand Lake Cruise', description: 'Wooden boat ride across glacial waters.'),
            TourStop(time: '03:00 PM', title: 'Hidden Waterfall Gorge', description: 'Private glacial cascade verified by Unmapped.', isHidden: true),
          ],
        ),
        DayPlan(
          dayNumber: 3,
          title: 'Kundol Lake High Trek',
          stops: [
            TourStop(time: '08:30 AM', title: 'Layeet Village Start', description: 'Hike through terraced mountain farms.'),
            TourStop(time: '01:00 PM', title: 'Kundol Lake Reflection', description: 'Mirror-still lake reflecting snow peaks.'),
          ],
        ),
        DayPlan(
          dayNumber: 4,
          title: 'Return via Bahrain Riverfront',
          stops: [
            TourStop(time: '10:00 AM', title: 'Bahrain Wooden Craft Market', description: 'Famous hand-carved deodar wood souvenirs.'),
            TourStop(time: '05:00 PM', title: 'Arrival back in Capital', description: 'Safe drop-off.'),
          ],
        ),
      ],
      inclusions: [
        '3 Nights Riverside Hotel in Kalam',
        '4x4 Jeep with seasoned mountain chauffeur',
        'Boat ride tickets on Mahodand Lake',
        'Daily breakfast & one fresh trout dinner',
      ],
      exclusions: [
        'Trekking poles & boots',
        'Beverages & additional room dining',
      ],
    ),
    ExperienceItem(
      id: 'mushkpuri-galiyat',
      title: 'Mushkpuri Top & Galiyat Trail',
      location: 'Murree & Galiyat',
      province: 'Punjab / KP',
      subtitle: 'Foggy pine forests & colonial heritage',
      days: 2,
      nights: 1,
      pricePkr: 12000,
      rating: 4.7,
      reviewsCount: 940,
      category: 'Mountains',
      heroAsset: AssetPaths.sceneGaliyat,
      isRecommended: false,
      isHiddenGem: false,
      aboutText:
          'Escape the heat into the misty, evergreen ridges of Nathia Gali, Dunga Gali, and the 9,240-foot summit of Mushkpuri. A weekend getaway filled with birdsong, historic walking trails, and fresh alpine air.',
      resortName: 'Nathia Gali Heritage Inn',
      resortNights: 1,
      meals: 'Breakfast & High Tea',
      transfers: 'Comfort AC Van',
      guide: 'Pipeline Trail Guide',
      itineraryDays: [
        DayPlan(
          dayNumber: 1,
          title: 'Pipeline Track & Nathia Gali',
          stops: [
            TourStop(time: '08:30 AM', title: 'Islamabad to Nathia Gali', description: 'Picturesque drive through pine-covered hills.'),
            TourStop(time: '11:00 AM', title: 'Historic Pipeline Track Walk', description: 'Gentle 4km heritage walk through wildlife sanctuary.'),
            TourStop(time: '04:00 PM', title: 'Miranjani Foothills Viewpoint', description: 'Stunning sunset over Ayubia valley.', isHidden: true),
          ],
        ),
        DayPlan(
          dayNumber: 2,
          title: 'Mushkpuri Peak Summit',
          stops: [
            TourStop(time: '08:00 AM', title: 'Mushkpuri Trailhead Ascent', description: 'Trek through pine trees and yellow water meadows.'),
            TourStop(time: '11:30 AM', title: 'Mushkpuri Summit (9,240 ft)', description: '360-degree views of Kashmir and Nanga Parbat on clear days.'),
            TourStop(time: '03:00 PM', title: 'Afternoon Tea & Return', description: 'Relaxed return drive to Islamabad/Rawalpindi.'),
          ],
        ),
      ],
      inclusions: [
        '1 Night stay in Nathia Gali',
        'AC Transport from/to Islamabad',
        'Guided trek with wildlife permit',
        'Breakfast and tea',
      ],
      exclusions: [
        'Pony rides or chairlift tickets',
        'Meals not mentioned',
      ],
    ),
    ExperienceItem(
      id: 'kumrat-forest',
      title: 'Kumrat Forest & Katora Lake',
      location: 'Kumrat Valley, Upper Dir',
      province: 'Khyber Pakhtunkhwa',
      subtitle: 'Untouched ancient forests & bowl lake',
      days: 5,
      nights: 4,
      pricePkr: 32000,
      rating: 4.9,
      reviewsCount: 650,
      category: 'Lakes',
      heroAsset: AssetPaths.sceneWaterfall,
      isRecommended: true,
      isHiddenGem: true,
      aboutText:
          'Known for sky-touching deodar trees, the emerald Panjkora River, and the high-altitude glacial Katora (Bowl) Lake. This is Pakistan’s most untouched alpine sanctuary.',
      resortName: 'Kumrat Glamping Eco-Resort',
      resortNights: 4,
      meals: 'All Camp Meals Included',
      transfers: 'High-clearance 4x4',
      guide: 'Dir Mountain Guide',
      itineraryDays: [
        DayPlan(
          dayNumber: 1,
          title: 'Dir Valley to Thal Village',
          stops: [
            TourStop(time: '07:00 AM', title: 'Drive to Upper Dir', description: 'Crossing Lowari Tunnel approach into Dir Kohistan.'),
            TourStop(time: '04:00 PM', title: 'Historic Thal Wooden Mosque', description: 'Ancient hand-carved cedar timber mosque.'),
          ],
        ),
        DayPlan(
          dayNumber: 2,
          title: 'Deep Kumrat Pine Forest',
          stops: [
            TourStop(time: '09:00 AM', title: 'Panjkora Riverbanks Safari', description: 'Dense pine tree forest canopy drive.'),
            TourStop(time: '02:00 PM', title: 'Kumrat Hidden Waterfall', description: 'Massive waterfall roaring through deep rock canyon.', isHidden: true),
          ],
        ),
        DayPlan(
          dayNumber: 3,
          title: 'Jahaz Banda Meadows Ascent',
          stops: [
            TourStop(time: '08:00 AM', title: 'Trek to Jahaz Banda', description: 'Vast alpine meadow surrounded by snowy peaks.'),
            TourStop(time: '03:00 PM', title: 'Stargazing Camp Set-up', description: 'Campfire under the Milky Way.'),
          ],
        ),
        DayPlan(
          dayNumber: 4,
          title: 'Katora Glacial Lake (11,500 ft)',
          stops: [
            TourStop(time: '07:30 AM', title: 'Ascent to Katora Lake', description: 'Hike across boulder fields to the glacial amphitheater.'),
            TourStop(time: '12:00 PM', title: 'Bowl Lake Blue Ice', description: 'Spectacular bowl-shaped crystal blue glacial lake.', isHidden: true),
          ],
        ),
        DayPlan(
          dayNumber: 5,
          title: 'Descent & Return',
          stops: [
            TourStop(time: '09:00 AM', title: 'Descent to Thal & Return Drive', description: 'Return safely home with unforgettable memories.'),
          ],
        ),
      ],
      inclusions: [
        '4 Nights accommodation (Glamping & Alpine Huts)',
        '4x4 Off-road Jeep throughout Upper Dir',
        'Camp gear, bonfires, and hot meals',
        'Local rescue & medical backup',
      ],
      exclusions: [
        'Personal sleeping bag (can be rented)',
        'Personal gear',
      ],
    ),
    ExperienceItem(
      id: 'skardu-shangrila',
      title: 'Skardu & Cold Desert Expedition',
      location: 'Skardu, Baltistan',
      province: 'Gilgit-Baltistan',
      subtitle: 'Cold desert sands & turquoise lakes',
      days: 6,
      nights: 5,
      pricePkr: 48000,
      rating: 4.9,
      reviewsCount: 1520,
      category: 'Adventure',
      heroAsset: AssetPaths.sceneMurree,
      isRecommended: false,
      isHiddenGem: false,
      aboutText:
          'The gateway to the Karakoram Giants (K2, Broad Peak). Explore Shangrila resort, the heart-shaped Upper Kachura lake, Katpana cold desert sand dunes, and the mighty Indus confluence.',
      resortName: 'Shangrila Resort Skardu',
      resortNights: 5,
      meals: 'Breakfast & Dinner',
      transfers: 'Prado 4x4 Cruiser',
      guide: 'Baltistan Mountain Master',
      itineraryDays: [
        DayPlan(
          dayNumber: 1,
          title: 'Arrival in Skardu',
          stops: [
            TourStop(time: '09:00 AM', title: 'Scenic Flight or Jaglot Drive', description: 'Overfly Nanga Parbat or drive Karakoram Highway.'),
            TourStop(time: '03:00 PM', title: 'Lower Kachura (Shangrila) Lake', description: 'Famous red pagoda cottages on turquoise lake.'),
          ],
        ),
        DayPlan(
          dayNumber: 2,
          title: 'Upper Kachura & Cold Desert',
          stops: [
            TourStop(time: '10:00 AM', title: 'Upper Kachura Lake Boat Trek', description: 'Pristine deep blue glacial lake.'),
            TourStop(time: '04:30 PM', title: 'Katpana Sand Dunes Sunset', description: 'High-altitude snow desert sand dunes.'),
          ],
        ),
        DayPlan(
          dayNumber: 3,
          title: 'Shigar Valley & Royal Fort',
          stops: [
            TourStop(time: '09:30 AM', title: 'Fong-Khar Shigar Fort', description: 'Restored 17th-century Raja Palace on the rock.'),
            TourStop(time: '02:30 PM', title: 'Blind Lake Secret Oasis', description: 'Hidden oasis between rugged granite cliffs.', isHidden: true),
          ],
        ),
        DayPlan(
          dayNumber: 4,
          title: 'Deosai Plains Roof of the World',
          stops: [
            TourStop(time: '08:00 AM', title: 'Ascent to Deosai National Park', description: 'Second highest alpine plateau in the world at 13,500 ft.'),
            TourStop(time: '01:00 PM', title: 'Sheosar Lake Panorama', description: 'Crystal lake with Nanga Parbat in the background.'),
          ],
        ),
        DayPlan(
          dayNumber: 5,
          title: 'Manthal Buddha Rock & Kharpocho Fort',
          stops: [
            TourStop(time: '10:00 AM', title: 'Ancient Manthal Buddha Relief', description: '8th-century rock carving of Lord Buddha.'),
            TourStop(time: '03:00 PM', title: 'Kharpocho Fort Lookout', description: 'King of Forts overlooking the entire Skardu valley.'),
          ],
        ),
        DayPlan(
          dayNumber: 6,
          title: 'Farewell Baltistan',
          stops: [
            TourStop(time: '11:00 AM', title: 'Skardu Bazaar & Departure', description: 'Shigar dried apricots, gemstones, and departure.'),
          ],
        ),
      ],
      inclusions: [
        '5 Nights stay in boutique resorts',
        'Dedicated 4x4 Prado SUV with fuel',
        'Deosai National Park entry permits',
        'Daily breakfast and traditional dinners',
      ],
      exclusions: [
        'Air tickets to/from Skardu',
        'Personal shopping',
      ],
    ),
  ];

  static ExperienceItem byId(String id) =>
      all.firstWhere((e) => e.id == id, orElse: () => all.first);

  static const List<PopularDestination> popularDestinations = [
    PopularDestination(
      id: 'swat',
      name: 'Swat',
      region: 'Khyber Pakhtunkhwa',
      rating: 4.9,
      asset: AssetPaths.sceneKalam,
      photoUrl: 'https://thumb.wikimedia.org/wikipedia/commons/thumb/c/cc/Malam_Jaba%2C_Swat%2C_Pakistan.JPG/960px-Malam_Jaba%2C_Swat%2C_Pakistan.JPG',
      experienceId: 'swat-escape',
      valleySlug: 'swat-malam-jabba',
    ),
    PopularDestination(
      id: 'malam-jabba',
      name: 'Malam Jabba',
      region: 'Swat',
      rating: 4.8,
      asset: AssetPaths.sceneKalam,
      photoUrl: 'https://thumb.wikimedia.org/wikipedia/commons/thumb/c/cc/Malam_Jaba%2C_Swat%2C_Pakistan.JPG/960px-Malam_Jaba%2C_Swat%2C_Pakistan.JPG',
      experienceId: 'malam-jabba-ridge',
      valleySlug: 'swat-malam-jabba',
    ),
    PopularDestination(
      id: 'hunza',
      name: 'Hunza Valley',
      region: 'Gilgit-Baltistan',
      rating: 4.9,
      asset: AssetPaths.sceneLake,
      photoUrl: 'https://thumb.wikimedia.org/wikipedia/commons/thumb/c/c5/Park_in_Swat_Valley_Pakistan.jpg/960px-Park_in_Swat_Valley_Pakistan.jpg',
      experienceId: 'kalam-mahodand',
      valleySlug: 'swat-malam-jabba',
    ),
    PopularDestination(
      id: 'skardu',
      name: 'Skardu',
      region: 'Gilgit-Baltistan',
      rating: 4.9,
      asset: AssetPaths.sceneMurree,
      experienceId: 'skardu-shangrila',
      valleySlug: 'swat-malam-jabba',
    ),
    PopularDestination(
      id: 'kumrat',
      name: 'Kumrat',
      region: 'Upper Dir',
      rating: 4.8,
      asset: AssetPaths.sceneWaterfall,
      experienceId: 'kumrat-forest',
      valleySlug: 'swat-malam-jabba',
    ),
    PopularDestination(
      id: 'nathia-gali',
      name: 'Nathia Gali',
      region: 'Galiyat',
      rating: 4.7,
      asset: AssetPaths.sceneGaliyat,
      experienceId: 'mushkpuri-galiyat',
      valleySlug: 'murree-galiyat',
    ),
  ];
}

class PopularDestination {
  const PopularDestination({
    required this.id,
    required this.name,
    required this.region,
    required this.rating,
    required this.asset,
    this.photoUrl,
    required this.experienceId,
    required this.valleySlug,
  });

  final String id;
  final String name;
  final String region;
  final double rating;
  final String asset;
  final String? photoUrl;
  final String experienceId;
  final String valleySlug;
}
