import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:share_plus/share_plus.dart';

import '../../../../core/constants/app_constants.dart';
import '../../../../core/constants/app_enums.dart';
import '../../../../core/router/route_names.dart';
import '../../../../core/theme/app_colors.dart';
import '../../../../core/theme/app_spacing.dart';
import '../../../../core/theme/app_typography.dart';
import '../../../../core/utils/formatters.dart';
import '../../../../core/widgets/badges.dart';
import '../../../../core/widgets/motion.dart';
import '../../../account/data/user_data.dart';
import '../../../trips/data/trip_models.dart';
import '../../../trips/data/trips_repository.dart';
import '../../../trips/presentation/providers/trips_providers.dart';
import '../../data/experiences_data.dart';

class ExperienceDetailScreen extends ConsumerStatefulWidget {
  const ExperienceDetailScreen({super.key, required this.experienceId});
  final String experienceId;

  @override
  ConsumerState<ExperienceDetailScreen> createState() => _ExperienceDetailScreenState();
}

class _ExperienceDetailScreenState extends ConsumerState<ExperienceDetailScreen> {
  int _activeTab = 0; // 0: Overview, 1: Itinerary, 2: Inclusions, 3: Reviews
  bool _isDescriptionExpanded = false;
  int _guestCount = 2;
  DateTime _bookingDate = DateTime.now().add(const Duration(days: 4));
  final List<Map<String, dynamic>> _userReviews = [];

  static const _tabs = ['Overview', 'Itinerary', 'Inclusions', 'Reviews'];

  String _monthName(int month) {
    const months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
    return months[(month - 1).clamp(0, 11)];
  }

  void _showBookingSheet(BuildContext context, ExperienceItem exp) {
    showModalBottomSheet<void>(
      context: context,
      isScrollControlled: true,
      backgroundColor: Colors.transparent,
      builder: (sheetContext) {
        return StatefulBuilder(
          builder: (ctx, setSheetState) {
            final totalPkr = exp.pricePkr * _guestCount;
            return Container(
              padding: EdgeInsets.only(
                top: 16,
                left: 20,
                right: 20,
                bottom: MediaQuery.paddingOf(ctx).bottom + 20,
              ),
              decoration: const BoxDecoration(
                color: AppColors.white,
                borderRadius: BorderRadius.vertical(top: Radius.circular(28)),
              ),
              child: Column(
                mainAxisSize: MainAxisSize.min,
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Center(
                    child: Container(
                      width: 42,
                      height: 4,
                      decoration: BoxDecoration(
                        color: AppColors.line,
                        borderRadius: BorderRadius.circular(2),
                      ),
                    ),
                  ),
                  const SizedBox(height: 18),
                  Row(
                    mainAxisAlignment: MainAxisAlignment.spaceBetween,
                    children: [
                      Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          Text(
                            'Book Expedition',
                            style: AppTypography.serif(
                              size: 24,
                              weight: FontWeight.w700,
                              color: AppColors.ink,
                            ),
                          ),
                          const SizedBox(height: 4),
                          Text(
                            '${exp.title} • ${exp.days} Days',
                            style: AppTypography.sans(
                              size: 13,
                              weight: FontWeight.w600,
                              color: AppColors.forestGreen,
                            ),
                          ),
                        ],
                      ),
                      Container(
                        padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 5),
                        decoration: BoxDecoration(
                          color: AppColors.tealMist,
                          borderRadius: BorderRadius.circular(8),
                        ),
                        child: Text(
                          'Verified Tour',
                          style: AppTypography.sans(
                            size: 11,
                            weight: FontWeight.w700,
                            color: AppColors.forestGreen,
                          ),
                        ),
                      ),
                    ],
                  ),
                  const SizedBox(height: 20),
                  // Number of Travelers Stepper
                  Row(
                    mainAxisAlignment: MainAxisAlignment.spaceBetween,
                    children: [
                      Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          Text('Number of Travelers', style: AppTypography.sans(size: 15, weight: FontWeight.w700, color: AppColors.ink)),
                          const SizedBox(height: 2),
                          Text('Seats reserved in 4x4 Jeep', style: AppTypography.sans(size: 12, color: AppColors.muted)),
                        ],
                      ),
                      Container(
                        decoration: BoxDecoration(
                          border: Border.all(color: AppColors.line),
                          borderRadius: BorderRadius.circular(999),
                        ),
                        child: Row(
                          children: [
                            IconButton(
                              icon: const Icon(Icons.remove, size: 18),
                              onPressed: _guestCount > 1
                                  ? () => setSheetState(() => _guestCount--)
                                  : null,
                            ),
                            Text(
                              '$_guestCount',
                              style: AppTypography.sans(size: 15, weight: FontWeight.w700, color: AppColors.ink),
                            ),
                            IconButton(
                              icon: const Icon(Icons.add, size: 18),
                              onPressed: _guestCount < 10
                                  ? () => setSheetState(() => _guestCount++)
                                  : null,
                            ),
                          ],
                        ),
                      ),
                    ],
                  ),
                  const SizedBox(height: 16),
                  // Travel Start Date
                  Row(
                    mainAxisAlignment: MainAxisAlignment.spaceBetween,
                    children: [
                      Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          Text('Departure Date', style: AppTypography.sans(size: 15, weight: FontWeight.w700, color: AppColors.ink)),
                          const SizedBox(height: 2),
                          Text(
                            '${_bookingDate.day} ${_monthName(_bookingDate.month)} ${_bookingDate.year}',
                            style: AppTypography.sans(size: 13, weight: FontWeight.w600, color: AppColors.forestGreen),
                          ),
                        ],
                      ),
                      TextButton.icon(
                        icon: const Icon(Icons.calendar_month_rounded, size: 18, color: AppColors.forestGreen),
                        label: Text('Change Date', style: AppTypography.sans(size: 13, weight: FontWeight.w600, color: AppColors.forestGreen)),
                        onPressed: () async {
                          final picked = await showDatePicker(
                            context: ctx,
                            initialDate: _bookingDate,
                            firstDate: DateTime.now(),
                            lastDate: DateTime.now().add(const Duration(days: 180)),
                          );
                          if (picked != null) {
                            setSheetState(() => _bookingDate = picked);
                          }
                        },
                      ),
                    ],
                  ),
                  const SizedBox(height: 16),
                  // Included Options Chips
                  Text('Included with Booking', style: AppTypography.sans(size: 13, weight: FontWeight.w700, color: AppColors.ink)),
                  const SizedBox(height: 8),
                  Wrap(
                    spacing: 8,
                    runSpacing: 8,
                    children: [
                      _bookingOptionChip('4x4 Mountain Jeep', Icons.directions_car_filled_rounded),
                      _bookingOptionChip('Certified Local Guide', Icons.person_pin_circle_rounded),
                      _bookingOptionChip('Resort Accommodations', Icons.hotel_rounded),
                      _bookingOptionChip('Park Entry Permits', Icons.verified_user_rounded),
                    ],
                  ),
                  const SizedBox(height: 20),
                  const Divider(height: 1, color: AppColors.line),
                  const SizedBox(height: 16),
                  // Price breakdown and Book CTA
                  Row(
                    mainAxisAlignment: MainAxisAlignment.spaceBetween,
                    children: [
                      Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          Text(
                            'Total Price ($_guestCount guests)',
                            style: AppTypography.sans(size: 12, color: AppColors.muted),
                          ),
                          const SizedBox(height: 2),
                          Text(
                            Fmt.pkr(totalPkr),
                            style: AppTypography.sans(
                              size: 22,
                              weight: FontWeight.w800,
                              color: AppColors.ink,
                            ),
                          ),
                        ],
                      ),
                      ElevatedButton(
                        style: ElevatedButton.styleFrom(
                          backgroundColor: AppColors.forestGreen,
                          padding: const EdgeInsets.symmetric(horizontal: 26, vertical: 14),
                          shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(999)),
                          elevation: 2,
                        ),
                        onPressed: () {
                          Navigator.pop(sheetContext);
                          final bookingCode = 'UNM-PK-${(1000 + DateTime.now().microsecond % 9000)}';
                          // 1. Add to user saved list
                          ref.read(userDataProvider.notifier).addId(UserKeys.saved, exp.id);

                          // 2. Create actual trip in repository so it appears in "Your Journeys"
                          final isMurree = exp.location.toLowerCase().contains('murree') ||
                              exp.location.toLowerCase().contains('galiyat');
                          final req = TripRequest(
                            regionSlug: isMurree ? 'murree-galiyat' : 'swat-malam-jabba',
                            startLat: AppConstants.pakistanCenterLat,
                            startLng: AppConstants.pakistanCenterLng,
                            startLabel: AppConstants.defaultStartLabel,
                            startDate: _bookingDate,
                            days: exp.days,
                            pace: Pace.normal,
                            interests: const {PlaceCategory.viewpoint, PlaceCategory.lake, PlaceCategory.waterfall},
                            budget: BudgetBand.mid,
                            vehicle: VehicleType.car,
                            people: _guestCount,
                          );
                          final created = ref.read(tripsRepositoryProvider).create(req);
                          ref.read(tripsRepositoryProvider).rename(created.id, '${exp.title} Expedition');
                          ref.invalidate(myTripsProvider);

                          _showBookingSuccessDialog(context, exp, bookingCode, totalPkr);
                        },
                        child: Text(
                          'Confirm & Reserve',
                          style: AppTypography.sans(
                            size: 14,
                            weight: FontWeight.w700,
                            color: AppColors.white,
                          ),
                        ),
                      ),
                    ],
                  ),
                ],
              ),
            );
          },
        );
      },
    );
  }

  Widget _bookingOptionChip(String label, IconData icon) {
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 6),
      decoration: BoxDecoration(
        color: AppColors.surfaceGrey,
        borderRadius: BorderRadius.circular(10),
        border: Border.all(color: AppColors.cardBorder),
      ),
      child: Row(
        mainAxisSize: MainAxisSize.min,
        children: [
          Icon(icon, size: 14, color: AppColors.forestGreen),
          const SizedBox(width: 5),
          Text(label, style: AppTypography.sans(size: 11, weight: FontWeight.w600, color: AppColors.ink)),
        ],
      ),
    );
  }

  void _showBookingSuccessDialog(
    BuildContext context,
    ExperienceItem exp,
    String bookingCode,
    int totalPkr,
  ) {
    showDialog<void>(
      context: context,
      builder: (dlgContext) {
        return Dialog(
          shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(24)),
          child: Padding(
            padding: const EdgeInsets.all(24),
            child: Column(
              mainAxisSize: MainAxisSize.min,
              children: [
                Container(
                  width: 64,
                  height: 64,
                  decoration: const BoxDecoration(
                    color: AppColors.tealMist,
                    shape: BoxShape.circle,
                  ),
                  child: const Icon(
                    Icons.check_circle_rounded,
                    color: AppColors.forestGreen,
                    size: 38,
                  ),
                ),
                const SizedBox(height: 18),
                Text(
                  'Reservation Confirmed!',
                  style: AppTypography.serif(
                    size: 22,
                    weight: FontWeight.w700,
                    color: AppColors.ink,
                  ),
                ),
                const SizedBox(height: 6),
                Text(
                  'Your expedition to ${exp.title} is officially reserved. A verified local mountain guide has been assigned to your journey.',
                  textAlign: TextAlign.center,
                  style: AppTypography.sans(
                    size: 13,
                    color: AppColors.muted,
                    height: 1.4,
                  ),
                ),
                const SizedBox(height: 20),
                Container(
                  padding: const EdgeInsets.all(16),
                  decoration: BoxDecoration(
                    color: AppColors.surfaceGrey,
                    borderRadius: BorderRadius.circular(16),
                    border: Border.all(color: AppColors.cardBorder),
                  ),
                  child: Column(
                    children: [
                      _receiptRow('Booking Code', bookingCode, isBold: true),
                      const SizedBox(height: 8),
                      _receiptRow('Travelers', '$_guestCount Guests'),
                      const SizedBox(height: 8),
                      _receiptRow('Departure', '${_bookingDate.day} ${_monthName(_bookingDate.month)} ${_bookingDate.year}'),
                      const SizedBox(height: 8),
                      _receiptRow('Total Reserved', Fmt.pkr(totalPkr), isGreen: true),
                    ],
                  ),
                ),
                const SizedBox(height: 24),
                Row(
                  children: [
                    Expanded(
                      child: OutlinedButton(
                        style: OutlinedButton.styleFrom(
                          padding: const EdgeInsets.symmetric(vertical: 13),
                          shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(999)),
                          side: const BorderSide(color: AppColors.line),
                        ),
                        onPressed: () => Navigator.pop(dlgContext),
                        child: Text(
                          'Done',
                          style: AppTypography.sans(
                            size: 14,
                            weight: FontWeight.w600,
                            color: AppColors.ink,
                          ),
                        ),
                      ),
                    ),
                    const SizedBox(width: 12),
                    Expanded(
                      child: ElevatedButton(
                        style: ElevatedButton.styleFrom(
                          backgroundColor: AppColors.forestGreen,
                          padding: const EdgeInsets.symmetric(vertical: 13),
                          shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(999)),
                        ),
                        onPressed: () {
                          Navigator.pop(dlgContext);
                          context.go(Routes.trips);
                        },
                        child: Text(
                          'View in Trips',
                          style: AppTypography.sans(
                            size: 14,
                            weight: FontWeight.w700,
                            color: AppColors.white,
                          ),
                        ),
                      ),
                    ),
                  ],
                ),
              ],
            ),
          ),
        );
      },
    );
  }

  Widget _receiptRow(String label, String value, {bool isBold = false, bool isGreen = false}) {
    return Row(
      mainAxisAlignment: MainAxisAlignment.spaceBetween,
      children: [
        Text(label, style: AppTypography.sans(size: 12, color: AppColors.muted)),
        Text(
          value,
          style: AppTypography.sans(
            size: 13,
            weight: isBold || isGreen ? FontWeight.w700 : FontWeight.w500,
            color: isGreen ? AppColors.forestGreen : AppColors.ink,
          ),
        ),
      ],
    );
  }

  void _showAddReviewSheet(BuildContext context, ExperienceItem exp) {
    int rating = 5;
    final controller = TextEditingController();
    showModalBottomSheet<void>(
      context: context,
      isScrollControlled: true,
      backgroundColor: Colors.transparent,
      builder: (sheetCtx) {
        return StatefulBuilder(
          builder: (ctx, setModalState) {
            return Container(
              padding: EdgeInsets.only(
                top: 18,
                left: 20,
                right: 20,
                bottom: MediaQuery.of(ctx).viewInsets.bottom + 20,
              ),
              decoration: const BoxDecoration(
                color: AppColors.white,
                borderRadius: BorderRadius.vertical(top: Radius.circular(28)),
              ),
              child: Column(
                mainAxisSize: MainAxisSize.min,
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Center(
                    child: Container(
                      width: 40,
                      height: 4,
                      decoration: BoxDecoration(color: AppColors.line, borderRadius: BorderRadius.circular(2)),
                    ),
                  ),
                  const SizedBox(height: 16),
                  Text('Share Your Experience', style: AppTypography.serif(size: 20, weight: FontWeight.w700, color: AppColors.ink)),
                  const SizedBox(height: 4),
                  Text('How was your trip to ${exp.title}?', style: AppTypography.sans(size: 13, color: AppColors.muted)),
                  const SizedBox(height: 16),
                  Row(
                    mainAxisAlignment: MainAxisAlignment.center,
                    children: [
                      for (int i = 1; i <= 5; i++)
                        IconButton(
                          iconSize: 32,
                          icon: Icon(
                            i <= rating ? Icons.star_rounded : Icons.star_outline_rounded,
                            color: AppColors.gold,
                          ),
                          onPressed: () => setModalState(() => rating = i),
                        ),
                    ],
                  ),
                  const SizedBox(height: 12),
                  TextField(
                    controller: controller,
                    maxLines: 3,
                    decoration: InputDecoration(
                      hintText: 'Describe the trail, guide, and hidden spots...',
                      hintStyle: AppTypography.sans(size: 13, color: AppColors.muted),
                      border: OutlineInputBorder(borderRadius: BorderRadius.circular(14), borderSide: const BorderSide(color: AppColors.line)),
                    ),
                  ),
                  const SizedBox(height: 16),
                  SizedBox(
                    width: double.infinity,
                    child: ElevatedButton(
                      style: ElevatedButton.styleFrom(
                        backgroundColor: AppColors.forestGreen,
                        padding: const EdgeInsets.symmetric(vertical: 14),
                        shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(999)),
                      ),
                      onPressed: () {
                        final text = controller.text.trim();
                        if (text.isNotEmpty) {
                          setState(() {
                            _userReviews.insert(0, {
                              'author': 'You (Verified Traveler)',
                              'date': 'Just now',
                              'rating': rating,
                              'text': text,
                            });
                          });
                        }
                        Navigator.pop(sheetCtx);
                        ScaffoldMessenger.of(context).showSnackBar(
                          SnackBar(
                            backgroundColor: AppColors.forestGreenDark,
                            behavior: SnackBarBehavior.floating,
                            shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(12)),
                            content: const Text('Thank you! Your verified review has been posted.'),
                          ),
                        );
                      },
                      child: Text('Submit Review', style: AppTypography.sans(size: 14, weight: FontWeight.w700, color: AppColors.white)),
                    ),
                  ),
                ],
              ),
            );
          },
        );
      },
    );
  }


  @override
  Widget build(BuildContext context) {
    final exp = ExperiencesData.byId(widget.experienceId);
    final isSaved = ref.watch(userDataProvider).ids(UserKeys.saved).contains(exp.id);
    final topInset = MediaQuery.paddingOf(context).top;

    return Scaffold(
      backgroundColor: AppColors.white,
      body: Stack(
        children: [
          // SCROLLABLE CONTENT
          SingleChildScrollView(
            padding: const EdgeInsets.only(bottom: 110),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                // HERO HEADER (Photo + Gradient + Title & Rating)
                SizedBox(
                  height: 380 + topInset,
                  child: Stack(
                    fit: StackFit.expand,
                    children: [
                      // High-res Scenic Mountain Image
                      Image.asset(
                        exp.heroAsset,
                        fit: BoxFit.cover,
                      ),

                      // Gradient Scrim
                      DecoratedBox(
                        decoration: BoxDecoration(
                          gradient: LinearGradient(
                            begin: Alignment.topCenter,
                            end: Alignment.bottomCenter,
                            colors: [
                              Colors.black.withValues(alpha: 0.5),
                              Colors.transparent,
                              Colors.black.withValues(alpha: 0.85),
                            ],
                            stops: const [0.0, 0.4, 1.0],
                          ),
                        ),
                      ),

                      // Top Controls (Back, Heart, Share)
                      Positioned(
                        top: topInset + 10,
                        left: AppSpacing.lg,
                        right: AppSpacing.lg,
                        child: Row(
                          mainAxisAlignment: MainAxisAlignment.spaceBetween,
                          children: [
                            // Frosted Circular Back Button
                            Pressable(
                              label: 'Back',
                              onTap: () => context.pop(),
                              child: Container(
                                width: 42,
                                height: 42,
                                decoration: BoxDecoration(
                                  color: Colors.black.withValues(alpha: 0.35),
                                  shape: BoxShape.circle,
                                  border: Border.all(color: Colors.white.withValues(alpha: 0.3)),
                                ),
                                child: const Icon(
                                  Icons.chevron_left_rounded,
                                  color: AppColors.white,
                                  size: 26,
                                ),
                              ),
                            ),
                            // Frosted Heart & Share Buttons
                            Row(
                              children: [
                                Pressable(
                                  label: 'Save',
                                  onTap: () {
                                    final nowSaved = !isSaved;
                                    ref.read(userDataProvider.notifier).toggle(UserKeys.saved, exp.id);
                                    ScaffoldMessenger.of(context).hideCurrentSnackBar();
                                    ScaffoldMessenger.of(context).showSnackBar(
                                      SnackBar(
                                        backgroundColor: AppColors.forestGreenDark,
                                        behavior: SnackBarBehavior.floating,
                                        shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(12)),
                                        content: Row(
                                          children: [
                                            Icon(
                                              nowSaved ? Icons.favorite_rounded : Icons.favorite_border_rounded,
                                              color: nowSaved ? AppColors.danger : AppColors.white,
                                              size: 20,
                                            ),
                                            const SizedBox(width: 10),
                                            Text(
                                              nowSaved ? 'Saved to your Wishlist!' : 'Removed from Wishlist',
                                              style: const TextStyle(fontWeight: FontWeight.w600, color: Colors.white),
                                            ),
                                          ],
                                        ),
                                        action: nowSaved
                                            ? SnackBarAction(
                                                label: 'View',
                                                textColor: AppColors.gold,
                                                onPressed: () => context.push(Routes.saved),
                                              )
                                            : null,
                                      ),
                                    );
                                  },
                                  child: Container(
                                    width: 42,
                                    height: 42,
                                    decoration: BoxDecoration(
                                      color: Colors.black.withValues(alpha: 0.35),
                                      shape: BoxShape.circle,
                                      border: Border.all(color: Colors.white.withValues(alpha: 0.3)),
                                    ),
                                    child: Icon(
                                      isSaved ? Icons.favorite_rounded : Icons.favorite_border_rounded,
                                      color: isSaved ? AppColors.danger : AppColors.white,
                                      size: 20,
                                    ),
                                  ),
                                ),
                                const SizedBox(width: 10),
                                Pressable(
                                  label: 'Share',
                                  onTap: () => SharePlus.instance.share(
                                    ShareParams(
                                      text: 'Check out ${exp.title} in Pakistan on Unmapped! ${exp.days} days adventure: ${exp.subtitle}',
                                      subject: exp.title,
                                    ),
                                  ),
                                  child: Container(
                                    width: 42,
                                    height: 42,
                                    decoration: BoxDecoration(
                                      color: Colors.black.withValues(alpha: 0.35),
                                      shape: BoxShape.circle,
                                      border: Border.all(color: Colors.white.withValues(alpha: 0.3)),
                                    ),
                                    child: const Icon(
                                      Icons.ios_share_rounded,
                                      color: AppColors.white,
                                      size: 19,
                                    ),
                                  ),
                                ),
                              ],
                            ),
                          ],
                        ),
                      ),

                      // Bottom Overlaid Title, Location, and Rating
                      Positioned(
                        left: AppSpacing.lg,
                        right: AppSpacing.lg,
                        bottom: 34,
                        child: Column(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: [
                            Text(
                              exp.title,
                              style: AppTypography.serif(
                                size: 32,
                                weight: FontWeight.w700,
                                color: AppColors.white,
                                letterSpacing: -0.6,
                              ),
                            ),
                            const SizedBox(height: 6),
                            Row(
                              children: [
                                const Icon(Icons.location_on_outlined, color: AppColors.white, size: 16),
                                const SizedBox(width: 4),
                                Text(
                                  '${exp.location} • ${exp.days} days • ${exp.nights} nights',
                                  style: AppTypography.sans(
                                    size: 13,
                                    weight: FontWeight.w500,
                                    color: AppColors.white.withValues(alpha: 0.9),
                                  ),
                                ),
                              ],
                            ),
                            const SizedBox(height: 8),
                            Row(
                              children: [
                                const Icon(Icons.star_rounded, color: AppColors.gold, size: 17),
                                const SizedBox(width: 4),
                                Text(
                                  '${exp.rating} (${exp.reviewsCount} reviews)',
                                  style: AppTypography.sans(
                                    size: 13,
                                    weight: FontWeight.w600,
                                    color: AppColors.white,
                                  ),
                                ),
                              ],
                            ),
                          ],
                        ),
                      ),
                    ],
                  ),
                ),

                // WHITE CURVED BODY SHEET (Overlapping hero)
                Transform.translate(
                  offset: const Offset(0, -18),
                  child: Container(
                    decoration: const BoxDecoration(
                      color: AppColors.white,
                      borderRadius: BorderRadius.vertical(top: Radius.circular(26)),
                    ),
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        const SizedBox(height: 16),

                        // TAB NAVIGATION (Overview, Itinerary, Inclusions, Reviews)
                        Padding(
                          padding: AppSpacing.screenPadding,
                          child: Row(
                            mainAxisAlignment: MainAxisAlignment.spaceBetween,
                            children: [
                              for (final (i, label) in _tabs.indexed)
                                Pressable(
                                  label: label,
                                  onTap: () => setState(() => _activeTab = i),
                                  child: Column(
                                    children: [
                                      Text(
                                        label,
                                        style: AppTypography.sans(
                                          size: 14,
                                          weight: _activeTab == i ? FontWeight.w700 : FontWeight.w500,
                                          color: _activeTab == i ? AppColors.forestGreen : AppColors.muted,
                                        ),
                                      ),
                                      const SizedBox(height: 6),
                                      AnimatedContainer(
                                        duration: const Duration(milliseconds: 200),
                                        height: 3,
                                        width: _activeTab == i ? 36 : 0,
                                        decoration: BoxDecoration(
                                          color: AppColors.forestGreen,
                                          borderRadius: BorderRadius.circular(999),
                                        ),
                                      ),
                                    ],
                                  ),
                                ),
                            ],
                          ),
                        ),

                        const Divider(height: 1, color: AppColors.line),
                        const SizedBox(height: 20),

                        // TAB CONTENT
                        Padding(
                          padding: AppSpacing.screenPadding,
                          child: switch (_activeTab) {
                            0 => _buildOverviewTab(exp),
                            1 => _buildItineraryTab(exp),
                            2 => _buildInclusionsTab(exp),
                            3 => _buildReviewsTab(exp),
                            _ => _buildOverviewTab(exp),
                          },
                        ),
                      ],
                    ),
                  ),
                ),
              ],
            ),
          ),

          // STICKY BOTTOM BOOKING BAR ($1,099/person | Book now ->)
          Positioned(
            left: 0,
            right: 0,
            bottom: 0,
            child: Container(
              padding: const EdgeInsets.symmetric(horizontal: 20, vertical: 16),
              decoration: BoxDecoration(
                color: AppColors.white,
                boxShadow: [
                  BoxShadow(
                    color: Colors.black.withValues(alpha: 0.08),
                    blurRadius: 16,
                    offset: const Offset(0, -4),
                  ),
                ],
              ),
              child: SafeArea(
                top: false,
                child: Row(
                  mainAxisAlignment: MainAxisAlignment.spaceBetween,
                  children: [
                    // Price / person
                    Column(
                      mainAxisSize: MainAxisSize.min,
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        RichText(
                          text: TextSpan(
                            children: [
                              TextSpan(
                                text: Fmt.pkr(exp.pricePkr),
                                style: AppTypography.sans(
                                  size: 20,
                                  weight: FontWeight.w800,
                                  color: AppColors.ink,
                                ),
                              ),
                              TextSpan(
                                text: ' / person',
                                style: AppTypography.sans(
                                  size: 13,
                                  weight: FontWeight.w400,
                                  color: AppColors.muted,
                                ),
                              ),
                            ],
                          ),
                        ),
                        const SizedBox(height: 2),
                        Text(
                          'Estimated budget • All included',
                          style: AppTypography.sans(
                            size: 11,
                            weight: FontWeight.w500,
                            color: AppColors.forestGreen,
                          ),
                        ),
                      ],
                    ),

                    // Big Rounded Dark Forest-Green Button (Book now ->)
                    Pressable(
                      label: 'Book now',
                      onTap: () => _showBookingSheet(context, exp),
                      child: Container(
                        padding: const EdgeInsets.symmetric(horizontal: 24, vertical: 15),
                        decoration: BoxDecoration(
                          color: AppColors.forestGreen,
                          borderRadius: BorderRadius.circular(999),
                          boxShadow: [
                            BoxShadow(
                              color: AppColors.forestGreen.withValues(alpha: 0.3),
                              blurRadius: 12,
                              offset: const Offset(0, 4),
                            ),
                          ],
                        ),
                        child: Row(
                          mainAxisSize: MainAxisSize.min,
                          children: [
                            Text(
                              'Book now',
                              style: AppTypography.sans(
                                size: 15,
                                weight: FontWeight.w700,
                                color: AppColors.white,
                              ),
                            ),
                            const SizedBox(width: 8),
                            const Icon(
                              Icons.arrow_forward_rounded,
                              color: AppColors.white,
                              size: 18,
                            ),
                          ],
                        ),
                      ),
                    ),
                  ],
                ),
              ),
            ),
          ),
        ],
      ),
    );
  }

  // OVERVIEW TAB (4 Feature Tiles, About this trip, Verified spots callout)
  Widget _buildOverviewTab(ExperienceItem exp) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        // 4 Highlight Feature Tiles (Resort stay, Breakfast, Transfers, Guide)
        Row(
          children: [
            _HighlightTile(
              icon: Icons.hotel_rounded,
              title: 'Resort stay',
              subtitle: '${exp.resortNights} nights',
            ),
            const SizedBox(width: 8),
            const _HighlightTile(
              icon: Icons.coffee_rounded,
              title: 'Breakfast',
              subtitle: 'Daily included',
            ),
            const SizedBox(width: 8),
            _HighlightTile(
              icon: Icons.directions_car_rounded,
              title: 'Transfers',
              subtitle: exp.transfers.split(' ').first,
            ),
            const SizedBox(width: 8),
            const _HighlightTile(
              icon: Icons.hiking_rounded,
              title: 'Guide',
              subtitle: 'Local Expert',
            ),
          ],
        ),

        const SizedBox(height: 24),

        // VERIFIED UNMAPPED HIDDEN SPOTS CALLOUT
        if (exp.isHiddenGem)
          Container(
            padding: const EdgeInsets.all(16),
            decoration: BoxDecoration(
              color: AppColors.tealMist,
              borderRadius: BorderRadius.circular(18),
              border: Border.all(color: AppColors.forestGreen.withValues(alpha: 0.2)),
            ),
            child: Row(
              children: [
                Container(
                  width: 44,
                  height: 44,
                  decoration: BoxDecoration(
                    color: AppColors.forestGreen,
                    borderRadius: BorderRadius.circular(12),
                  ),
                  child: const Icon(
                    Icons.explore_rounded,
                    color: AppColors.white,
                    size: 24,
                  ),
                ),
                const SizedBox(width: 14),
                Expanded(
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text(
                        'Verified Hidden Spots Included',
                        style: AppTypography.sans(
                          size: 14,
                          weight: FontWeight.w700,
                          color: AppColors.forestGreenDark,
                        ),
                      ),
                      const SizedBox(height: 3),
                      Text(
                        'Includes 2 secluded waterfalls and ridges verified from local scouts and community posts.',
                        style: AppTypography.sans(
                          size: 12,
                          weight: FontWeight.w400,
                          color: AppColors.forestGreenDark.withValues(alpha: 0.85),
                        ),
                      ),
                    ],
                  ),
                ),
              ],
            ),
          ),

        const SizedBox(height: 24),

        // "About this trip" SECTION
        Text(
          'About this trip',
          style: AppTypography.sans(
            size: 18,
            weight: FontWeight.w700,
            color: AppColors.ink,
          ),
        ),
        const SizedBox(height: 10),
        Text(
          exp.aboutText,
          maxLines: _isDescriptionExpanded ? null : 3,
          overflow: _isDescriptionExpanded ? null : TextOverflow.ellipsis,
          style: AppTypography.sans(
            size: 14,
            weight: FontWeight.w400,
            height: 1.6,
            color: AppColors.muted,
          ),
        ),
        const SizedBox(height: 6),
        Pressable(
          label: _isDescriptionExpanded ? 'Read less' : 'Read more',
          onTap: () => setState(() => _isDescriptionExpanded = !_isDescriptionExpanded),
          child: Row(
            mainAxisSize: MainAxisSize.min,
            children: [
              Text(
                _isDescriptionExpanded ? 'Read less' : 'Read more',
                style: AppTypography.sans(
                  size: 13,
                  weight: FontWeight.w600,
                  color: AppColors.forestGreen,
                ),
              ),
              const SizedBox(width: 4),
              Icon(
                _isDescriptionExpanded ? Icons.keyboard_arrow_up_rounded : Icons.keyboard_arrow_down_rounded,
                color: AppColors.forestGreen,
                size: 18,
              ),
            ],
          ),
        ),

        const SizedBox(height: 24),

        // SAFETY & DIFFICULTY
        Row(
          children: [
            Expanded(
              child: Container(
                padding: const EdgeInsets.all(14),
                decoration: BoxDecoration(
                  color: AppColors.surfaceGrey,
                  borderRadius: BorderRadius.circular(14),
                ),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text('Safety Rating', style: AppTypography.sans(size: 12, color: AppColors.muted)),
                    const SizedBox(height: 4),
                    Text('Tier A (Verified Safe)', style: AppTypography.sans(size: 14, weight: FontWeight.w700, color: AppColors.forestGreen)),
                  ],
                ),
              ),
            ),
            const SizedBox(width: 10),
            Expanded(
              child: Container(
                padding: const EdgeInsets.all(14),
                decoration: BoxDecoration(
                  color: AppColors.surfaceGrey,
                  borderRadius: BorderRadius.circular(14),
                ),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text('Best Season', style: AppTypography.sans(size: 12, color: AppColors.muted)),
                    const SizedBox(height: 4),
                    Text('May — October', style: AppTypography.sans(size: 14, weight: FontWeight.w700, color: AppColors.ink)),
                  ],
                ),
              ),
            ),
          ],
        ),
      ],
    );
  }

  // ITINERARY TAB (Day-by-day plan)
  Widget _buildItineraryTab(ExperienceItem exp) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Text(
          '${exp.days} Days Detailed Schedule',
          style: AppTypography.sans(size: 18, weight: FontWeight.w700, color: AppColors.ink),
        ),
        const SizedBox(height: 14),
        for (final day in exp.itineraryDays) ...[
          Container(
            margin: const EdgeInsets.only(bottom: 18),
            padding: const EdgeInsets.all(16),
            decoration: BoxDecoration(
              color: AppColors.white,
              borderRadius: BorderRadius.circular(18),
              border: Border.all(color: AppColors.line),
              boxShadow: [
                BoxShadow(
                  color: Colors.black.withValues(alpha: 0.02),
                  blurRadius: 8,
                  offset: const Offset(0, 2),
                ),
              ],
            ),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Row(
                  children: [
                    Container(
                      padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 4),
                      decoration: BoxDecoration(
                        color: AppColors.forestGreen,
                        borderRadius: BorderRadius.circular(999),
                      ),
                      child: Text(
                        'Day ${day.dayNumber}',
                        style: AppTypography.sans(size: 12, weight: FontWeight.w700, color: AppColors.white),
                      ),
                    ),
                    const SizedBox(width: 10),
                    Expanded(
                      child: Text(
                        day.title,
                        style: AppTypography.sans(size: 15, weight: FontWeight.w700, color: AppColors.ink),
                      ),
                    ),
                  ],
                ),
                const SizedBox(height: 12),
                for (final stop in day.stops)
                  Padding(
                    padding: const EdgeInsets.symmetric(vertical: 6),
                    child: Row(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Text(
                          stop.time,
                          style: AppTypography.sans(size: 12, weight: FontWeight.w600, color: AppColors.forestGreen),
                        ),
                        const SizedBox(width: 12),
                        Expanded(
                          child: Column(
                            crossAxisAlignment: CrossAxisAlignment.start,
                            children: [
                              Row(
                                children: [
                                  Text(
                                    stop.title,
                                    style: AppTypography.sans(size: 14, weight: FontWeight.w600, color: AppColors.ink),
                                  ),
                                  if (stop.isHidden) ...[
                                    const SizedBox(width: 6),
                                    const HiddenBadge(compact: true),
                                  ],
                                ],
                              ),
                              const SizedBox(height: 2),
                              Text(
                                stop.description,
                                style: AppTypography.sans(size: 12, color: AppColors.muted),
                              ),
                            ],
                          ),
                        ),
                      ],
                    ),
                  ),
              ],
            ),
          ),
        ],
      ],
    );
  }

  // INCLUSIONS TAB
  Widget _buildInclusionsTab(ExperienceItem exp) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Text('What is included', style: AppTypography.sans(size: 18, weight: FontWeight.w700, color: AppColors.ink)),
        const SizedBox(height: 12),
        for (final inc in exp.inclusions)
          Padding(
            padding: const EdgeInsets.symmetric(vertical: 6),
            child: Row(
              children: [
                const Icon(Icons.check_circle_rounded, color: AppColors.forestGreen, size: 20),
                const SizedBox(width: 12),
                Expanded(child: Text(inc, style: AppTypography.sans(size: 14, color: AppColors.ink))),
              ],
            ),
          ),
        const SizedBox(height: 20),
        Text('What is not included', style: AppTypography.sans(size: 18, weight: FontWeight.w700, color: AppColors.ink)),
        const SizedBox(height: 12),
        for (final exc in exp.exclusions)
          Padding(
            padding: const EdgeInsets.symmetric(vertical: 6),
            child: Row(
              children: [
                const Icon(Icons.cancel_rounded, color: AppColors.danger, size: 20),
                const SizedBox(width: 12),
                Expanded(child: Text(exc, style: AppTypography.sans(size: 14, color: AppColors.muted))),
              ],
            ),
          ),
      ],
    );
  }

  // REVIEWS TAB
  Widget _buildReviewsTab(ExperienceItem exp) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Row(
          children: [
            Text('${exp.rating}', style: AppTypography.sans(size: 38, weight: FontWeight.w800, color: AppColors.ink)),
            const SizedBox(width: 14),
            Expanded(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Row(
                    children: [
                      for (int i = 0; i < 5; i++)
                        const Icon(Icons.star_rounded, color: AppColors.gold, size: 20),
                    ],
                  ),
                  const SizedBox(height: 4),
                  Text('Based on ${exp.reviewsCount + _userReviews.length} verified reviews', style: AppTypography.sans(size: 12, color: AppColors.muted)),
                ],
              ),
            ),
            OutlinedButton.icon(
              style: OutlinedButton.styleFrom(
                side: const BorderSide(color: AppColors.forestGreen),
                shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(999)),
                padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 8),
              ),
              icon: const Icon(Icons.edit_note_rounded, size: 16, color: AppColors.forestGreen),
              label: Text('Review', style: AppTypography.sans(size: 12, weight: FontWeight.w700, color: AppColors.forestGreen)),
              onPressed: () => _showAddReviewSheet(context, exp),
            ),
          ],
        ),
        const SizedBox(height: 20),
        for (final r in _userReviews) ...[
          _ReviewItem(
            author: r['author'] as String,
            date: r['date'] as String,
            rating: r['rating'] as int,
            text: r['text'] as String,
          ),
          const SizedBox(height: 14),
        ],
        const _ReviewItem(
          author: 'Hamza Farooq',
          date: '2 weeks ago',
          rating: 5,
          text: 'The secret ridge viewpoint was completely unbelievable! No tourists, crystal fresh air, and our jeep driver was super professional.',
        ),
        const SizedBox(height: 14),
        const _ReviewItem(
          author: 'Ayesha Malik',
          date: 'Last month',
          rating: 5,
          text: 'Best family trip we took to Swat. The app guided us away from highway traffic and the resort stay in Kalam was top notch.',
        ),
      ],
    );
  }
}

class _HighlightTile extends StatelessWidget {
  const _HighlightTile({
    required this.icon,
    required this.title,
    required this.subtitle,
  });

  final IconData icon;
  final String title;
  final String subtitle;

  @override
  Widget build(BuildContext context) {
    return Expanded(
      child: Container(
        padding: const EdgeInsets.symmetric(vertical: 12, horizontal: 8),
        decoration: BoxDecoration(
          color: AppColors.surfaceGrey,
          borderRadius: BorderRadius.circular(16),
          border: Border.all(color: AppColors.cardBorder),
        ),
        child: Column(
          children: [
            Icon(icon, color: AppColors.forestGreen, size: 22),
            const SizedBox(height: 6),
            Text(
              title,
              maxLines: 1,
              overflow: TextOverflow.ellipsis,
              style: AppTypography.sans(
                size: 11,
                weight: FontWeight.w700,
                color: AppColors.ink,
              ),
            ),
            const SizedBox(height: 2),
            Text(
              subtitle,
              maxLines: 1,
              overflow: TextOverflow.ellipsis,
              style: AppTypography.sans(
                size: 10,
                weight: FontWeight.w400,
                color: AppColors.muted,
              ),
            ),
          ],
        ),
      ),
    );
  }
}

class _ReviewItem extends StatelessWidget {
  const _ReviewItem({
    required this.author,
    required this.date,
    required this.rating,
    required this.text,
  });

  final String author;
  final String date;
  final int rating;
  final String text;

  @override
  Widget build(BuildContext context) {
    return Container(
      padding: const EdgeInsets.all(14),
      decoration: BoxDecoration(
        color: AppColors.surfaceGrey,
        borderRadius: BorderRadius.circular(16),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            mainAxisAlignment: MainAxisAlignment.spaceBetween,
            children: [
              Text(author, style: AppTypography.sans(size: 14, weight: FontWeight.w700, color: AppColors.ink)),
              Text(date, style: AppTypography.sans(size: 12, color: AppColors.muted)),
            ],
          ),
          const SizedBox(height: 4),
          Row(
            children: [
              for (int i = 0; i < rating; i++)
                const Icon(Icons.star_rounded, color: AppColors.gold, size: 15),
            ],
          ),
          const SizedBox(height: 6),
          Text(text, style: AppTypography.sans(size: 13, height: 1.4, color: AppColors.ink)),
        ],
      ),
    );
  }
}
