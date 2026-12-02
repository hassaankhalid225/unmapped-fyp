/// All user-facing copy. Ready to move to ARB files for Urdu (Phase 2).
abstract final class AppStrings {
  // generic
  static const retry = 'Try again';
  static const cancel = 'Cancel';
  static const save = 'Save';
  static const delete = 'Delete';
  static const back = 'Back';
  static const continueLabel = 'Continue';
  static const skip = 'Skip';
  static const notNow = 'Not now';
  static const required = 'Required';
  static const somethingWrong = 'Something went wrong';
  static const noInternet = "You're offline. Showing saved data.";

  // onboarding
  static const onboardingTitles = [
    "Go where the crowds don't",
    'Plans that actually fit a day',
    'Travel safer, even offline',
  ];
  static const onboardingBodies = [
    'Waterfalls, ridges and lakes that local travellers talk about, checked before they reach your plan.',
    'Real mountain travel times, opening hours and daylight, organised day by day.',
    'Road and weather alerts on your route. Save trips for places with no signal.',
  ];
  static const getStarted = 'Get started';

  // auth
  static const login = 'Log in';
  static const loginTitle = 'Welcome back';
  static const loginBody = 'Your trips are right where you left them.';
  static const register = 'Create account';
  static const registerTitle = 'Your first trip starts here';
  static const registerBody = 'Free to use. Takes under a minute.';
  static const email = 'Email';
  static const password = 'Password';
  static const fullName = 'Your name';
  static const noAccount = 'New here? Create an account';
  static const haveAccount = 'Already have one? Log in';
  static const passwordRule = '8+ characters with a letter and a number';
  static const invalidEmail = 'Enter a valid email';
  static const logout = 'Log out';
  static const showPassword = 'Show password';
  static const hidePassword = 'Hide password';

  // explore
  static const exploreTitle = 'Kahan\nchalein?';
  static String greeting(String name) => 'Salam, $name';
  static const greetingFallback = 'Salam';
  static const searchHint = 'Search a place or valley';
  static const pickValley = 'Pick a valley';
  static const fewKnow = 'Few people know these';
  static String sureOf(String percent) => '$percent sure';

  // search
  static const all = 'All';
  static const hiddenOnly = 'Hidden only';
  static const recent = 'Recent';
  static const clearSearch = 'Clear search';
  static const noResults = 'No places match that. Try another name.';
  static const searchStart = 'Type a place, a valley or a kind of spot.';
  static String resultCount(int n) => n == 1 ? '1 place' : '$n places';

  // planner
  static const planTrip = 'Plan a trip';
  static String yourTrip(String region) => 'Your $region trip';
  static const newTrip = 'Your next trip';
  static const whereTo = 'Where to?';
  static const startingFrom = 'From';
  static const startDate = 'Starting';
  static const useMyLocation = 'Use my location';
  static const myLocation = 'My location';
  static const howManyDays = 'How many days?';
  static const howTravel = 'How do you like to travel?';
  static const interests = 'What do you love?';
  static const budgetTransport = 'Budget and transport';
  static const budget = 'Budget';
  static const vehicle = 'Travelling by';
  static const done = 'Done';
  static const buildTrip = 'Start my trip';
  static const destination = 'To';
  static const chooseDestination = 'Choose a destination';
  static const useCurrent = 'Use current location';
  static const destinationTitle = 'Where to?';
  static const destinationHint = 'Search anywhere in Pakistan';
  static const fewerDays = 'One day less';
  static const moreDays = 'One day more';
  static const daysRange = '1 to 10 days';
  static String buildingTrip(String region) => 'Building your $region trip';
  static const generating = 'Finding hidden spots and fitting them around opening hours and daylight.';

  // itinerary
  static const day = 'Day';
  static const reroute = 'Re-route';
  static const rerouteTitle = 'Change this plan';
  static const rerouteBody = "We'll swap in new places and keep your route sensible.";
  static const rerouteWhat = 'What should change?';
  static const rerouteWholeTrip = 'Whole trip';
  static String rerouteOnly(String day) => 'Only $day';
  static const keepFavourites = 'How much to keep';
  static const keepNone = 'All new';
  static const keepMost = 'Keep most';
  static const lockHint = 'Tap the lock on a stop to keep that place.';
  static String lockedStay(int n) => n == 1 ? '1 locked place will stay.' : '$n locked places will stay.';
  static const reroutingBusy = 'Finding new places';
  static const savingBusy = 'Saving this trip';
  static const hidden = 'Hidden spot';
  static const navigate = 'Navigate';
  static const saveOffline = 'Save offline';
  static const downloaded = 'Saved offline';
  static const distance = 'Distance';
  static const driving = 'Driving';
  static const hiddenSpots = 'Hidden spots';
  static const pkrBudget = 'PKR budget';
  static const noStopsDay = 'No stops this day. Try Re-route.';
  static const keepPlace = 'Keep this place';
  static const unlockPlace = 'Unlock this place';
  static const tripOptions = 'Trip options';
  static const earlierVersions = 'Earlier versions';
  static const deleteTrip = 'Delete trip';
  static const deleteTripBody = 'This removes the trip and its saved offline copy.';
  static const noVersions = 'This is the first version of the trip.';
  static const restore = 'Restore';
  static const restored = 'Restored that version';
  static String versionLabel(int n) => 'Version $n';
  static const alertsTitle = 'Alerts on your route';
  static const see = 'See';
  static String moreAlerts(String title, int n) => '$title (+$n more)';
  static String nextDrive(String time) => 'Next drive $time';
  static String fromStart(String label, String km, String time) => 'From $label, $km, $time';
  static String stopTimes(String a, String b) => '$a to $b';
  static String stopLabel(int n, String name, bool hidden) => 'Stop $n, $name${hidden ? ', hidden spot' : ''}';
  static const km = 'km';
  static const budgetBreakdown = 'Estimated budget';
  static const fuel = 'Fuel';
  static const entryFees = 'Entry fees';
  static const food = 'Food';
  static const stay = 'Stay';
  static const total = 'Total';

  // place
  static const iVisited = 'I visited';
  static String sureReal(String percent) => "$percent sure it's real and reachable";
  static const bestMonths = 'Best months';
  static const monthLetters = ['J', 'F', 'M', 'A', 'M', 'J', 'J', 'A', 'S', 'O', 'N', 'D'];
  static const bestMonthsAll = 'Good all year';
  static const access = 'To reach, 5 is hardest';
  static String outOfFive(int n) => '$n of 5';
  static const visitTime = 'Typical visit';
  static const entryFee = 'Entry';
  static const free = 'Free';
  static String safety(String tier) => 'Safety $tier';
  static const checkinQueued = 'Saved. It will sync when you are online.';
  static const locationUnavailable = 'Location unavailable. Turn on GPS and try again.';

  // review
  static String madeIt(String place) => 'You made it to $place';
  static const madeItFallback = 'You made it';
  static const madeItBody = 'Your visit helps other travellers trust this spot.';
  static const howWasIt = 'How was it?';
  static const tellNext = 'Tell the next traveller';
  static const tellNextHint = 'Road condition, best time, what to bring';
  static const postReview = 'Post review';
  static const reviewPosted = 'Review posted. Thank you.';
  static const pickStars = 'Choose a star rating first.';
  static String starLabel(int n) => n == 1 ? '1 star' : '$n stars';

  // submit spot
  static const addSpot = 'Add a hidden spot';
  static const submitTitle = "Know a place we don't?";
  static const submitBody = 'A moderator checks every spot before it reaches other travellers.';
  static const region = 'Which valley?';
  static const placeName = 'Place name';
  static const placeNameHint = 'What locals call it';
  static const placeType = 'Type of place';
  static const whereIsIt = 'Where is it? Tap the map.';
  static const howGetThere = 'How do you get there?';
  static const howGetThereHint = 'Road, hike, best season, any risks';
  static const sendChecking = 'Send for checking';
  static const submitted = 'Sent. A moderator will check it.';
  static const needPin = 'Tap the map to mark the spot.';
  static const needRegion = 'Choose a valley first.';
  static String typedDescription(String type, String body) => 'Type: $type. $body';

  // tabs
  static const tabExplore = 'Explore';
  static const tabTrips = 'Trips';
  static const tabProfile = 'Profile';
  static const myTrips = 'Your trips';
  static const noTrips = 'No trips yet';
  static const noTripsBody = "Tell us where and for how long. We'll map out the days.";
  static String dateRange(String from, String to) => '$from to $to';
  static String dayCount(int n) => n == 1 ? '1 day' : '$n days';

  // emergency
  static const emergency = 'Emergency numbers';
  static const emergencyBody = 'These work without internet. Tap a number to call.';
  static String call(String name) => 'Call $name';

  // profile
  static const trips = 'Trips';
  static const savedOffline = 'Saved offline';
  static const waitingSync = 'Waiting to sync';
  static const syncCheckins = 'Sync offline check-ins';
  static String waiting(int n) => '$n waiting';
  static String synced(int n) => n == 1 ? 'Synced 1 item' : 'Synced $n items';
  static const photoCredits = 'Photo credits';
  static String photoBy(String name) => 'Photo: $name';
  static const support = 'Help and support';
  static const deleteAccount = 'Delete account';
  static const deleteAccountBody = 'This permanently removes your account and trips. It cannot be undone.';

  // google
  static const continueGoogle = 'Continue with Google';
  static const googleFailed = 'Google sign-in is not available right now. Try email and password.';

  // forgot password
  static const forgotLink = 'Forgot password?';
  static const forgotTitle = 'Locked out?';
  static const forgotBody = "Enter your email and we'll send you a reset code.";
  static const sendLink = 'Send reset code';
  static const forgotSentTitle = 'Check your inbox';
  static String forgotSentBody(String email) => 'If $email has an account, a reset code is on its way. Enter it below with a new password.';
  static const backToLogin = 'Back to log in';

  // valley
  static String placesCount(int n) => n == 1 ? '1 place' : '$n places';
  static const hiddenCount = 'hidden';
  static const verified = 'verified';
  static String planValley(String name) => 'Plan $name';
  static const browseMap = 'Map';
  static const guides = 'Guides';
  static const saved = 'Saved';

  // explore map
  static const mapTitle = 'All spots';

  // notifications
  static const notifications = 'Notifications';
  static const markAllRead = 'Mark all read';
  static const today = 'Today';
  static const earlier = 'Earlier';
  static String hoursAgo(int h) => h < 24 ? '${h}h ago' : '${h ~/ 24}d ago';

  // reviews
  static const reviews = 'Reviews';
  static String reviewsCount(int n) => n == 1 ? '1 review' : '$n reviews';
  static String seeReviews(int n) => 'Read all $n reviews';
  static String daysAgo(int d) => d == 0 ? 'Today' : '$d days ago';
  static const you = 'You';
  static const noReviewsYet = 'No reviews yet. Be the first to review this place.';
  static const noNotificationsYet = "You're all caught up. Trip and safety alerts will show up here.";
  static const whatsNearby = 'Fuel, food and help nearby';

  // nearby
  static const nearbyTitle = 'Nearby';
  static String nearbyAround(String place) => 'Around $place';
  static const openNow = 'Open';
  static const closedNow = 'Closed';
  static const directions = 'Directions';
  static const nearbyFailed = 'Could not load nearby places.';
  static const nothingNearby = 'Nothing found within 15 km.';
  static const fuelStations = 'Fuel';
  static const hospitals = 'Medical';
  static const restaurants = 'Food';
  static const cash = 'ATM';
  static const hotels = 'Stay';

  // trip extras
  static const fullMap = 'Full map';
  static const weatherTitle = 'Weather';
  static const renameTrip = 'Rename trip';
  static const shareTrip = 'Share trip';
  static const tripName = 'Trip name';
  static const groupTrip = 'Group trip';
  static const familyShare = 'Family share';
  static String shareText(String title, String dates, int stops) => '$title, $dates. $stops stops planned on Unmapped.';
  static String tripSavedBody(String title) => '$title is ready to use with no signal.';
  static const wxClear = 'Clear sky';
  static const wxPartly = 'Partly cloudy';
  static const wxCloudy = 'Cloudy';
  static const wxFog = 'Foggy';
  static const wxRain = 'Rain';
  static const wxSnow = 'Snow';
  static const wxStorm = 'Thunderstorm';
  static const dressWarm = 'Pack a warm layer for the evening.';
  static const dressRain = 'Carry a rain jacket. Paths get slippery.';
  static const dressFine = 'Good day to be outside.';
  static const noForecast = 'No forecast for this day yet.';

  // start picker
  static const pickStartTitle = 'Starting from';
  static const pickStartHint = 'Search a city or address';
  static const placesFailed = 'Search is unavailable right now.';

  // profile extras
  static const editProfile = 'Edit profile';
  static const homeCity = 'Home city';
  static const homeCityHint = 'Where trips usually start';
  static const profileSaved = 'Profile saved';
  static const preferences = 'Travel preferences';
  static const preferencesBody = 'New trips start with these. You can still change them on each plan.';
  static const preferencesSaved = 'Preferences saved';
  static const savePreferences = 'Save preferences';
  static const settings = 'Settings';
  static const settingsAlerts = 'Alerts';
  static const notifyRoad = 'Road and weather alerts';
  static const notifyRoadHint = 'For places on your saved trips';
  static const notifyTrips = 'Trip reminders';
  static const notifyTripsHint = 'Before you leave, and when a trip is saved';
  static const testNotification = 'Send a test notification';
  static const testTitle = 'Notifications are on';
  static const testBody = 'This is how Unmapped will reach you on the road.';
  static const settingsData = 'Data';
  static const wifiPhotos = 'Save mobile data';
  static const wifiPhotosHint = 'Keep map and photos light on slow networks';
  static const offlineTrips = 'Offline trips';
  static const settingsAbout = 'About';
  static const help = 'Help and questions';
  static const about = 'About Unmapped';
  static const legal = 'Privacy and terms';
  static const emailUs = 'Email support';
  static const stillStuck = 'Still stuck?';
  static const stillStuckBody = 'Write to us and a person will reply.';
  static const savedPlaces = 'Saved places';
  static const savedEmpty = 'Tap the heart on any place to keep it here.';
  static const removeSaved = 'Remove from saved';
  static const addSaved = 'Save this place';
  static const visitedTitle = 'Your travel passport';
  static const visitedEmpty = 'Tap "I visited" at a place to earn its stamp.';
  static const stamps = 'stamps';
  static const yourReviews = 'Your reviews';
  static const visited = 'Places visited';
  static const mySpots = 'Your submitted spots';
  static const mySpotsEmpty = 'Spots you send for checking show up here.';
  static const stageSent = 'Sent';
  static const stageChecking = 'Being checked';
  static const stageLive = 'Live';
  static const offlineEmpty = 'Trips you save for no-signal areas show up here.';
  static const offlineHint = 'These open without internet.';
  static const remove = 'Remove';
  static String offlineCount(int n) => n == 1 ? '1 trip ready' : '$n trips ready';
  static const aboutBody = 'Unmapped builds day-by-day trips around the places locals know and most maps miss.';
  static const version = 'Version';
  static const mapsBy = 'Maps';
  static const mapsByValue = 'Google Maps and OpenStreetMap contributors';
  static const weatherBy = 'Weather';
  static const weatherByValue = 'Open-Meteo';
  static const privacy = 'Privacy';
  static const terms = 'Terms';
  static const privacyText = [
    ('What we keep', 'Your name, email, trips, reviews and the places you check in to.'),
    ('Your location', 'Used only when you ask, such as for a start point or a check-in. Family share is opt-in, time-limited and can be stopped at any moment.'),
    ('Your photos', 'Albums stay on your phone.'),
    ('Deleting', 'Delete your account from Profile and your personal data goes with it.'),
  ];
  static const termsText = [
    ('Travel at your own risk', 'Mountain roads change quickly. Check local conditions before you set out.'),
    ('Hidden spots', 'Spots are checked, but a safety tier is a guide and not a promise.'),
    ('What you post', 'Reviews and spots must be honest and your own. Moderators can remove them.'),
    ('Respect the place', 'Leave no litter and follow local customs and landowners.'),
  ];

  // family share
  static const familyTitle = 'Let family follow along';
  static const familyBody = 'They see your location only while this is on.';
  static const whoCanSee = 'Who can see you';
  static const forHowLong = 'For how long';
  static String hoursLabel(int h) => h < 24 ? '$h hours' : '${h ~/ 24} ${h == 24 ? 'day' : 'days'}';
  static const familyConsent = 'I agree to share my live location with these people until the time ends.';
  static const startSharing = 'Start sharing';
  static const pickPerson = 'Say who you are sharing with.';
  static const sharingLive = 'Sharing live';
  static String sharingUntil(String time) => 'Until $time';
  static String sharingWith(String names) => 'Visible to $names';
  static const stopSharing = 'Stop sharing';
  static const nearStop = 'Last seen near';

  // group trip
  static const inviteCode = 'Invite code';
  static const copyInvite = 'Share invite';
  static String inviteText(String title, String code) => 'Join my trip "$title" on Unmapped. Code: $code';
  static String membersGoing(int n) => '$n going';
  static const voteStops = 'Vote on stops';
  static const whoGoing = "Who's going";
  static String votes(int n) => n == 1 ? '1 vote' : '$n votes';

  // guides
  static const guidesTitle = 'Local guides';
  static const guidesBody = 'People who grew up on these roads.';
  static const topPick = 'Top rated';
  static String perDay(String price) => '$price a day';
  static String yearsTrips(int y, int t) => '$y years, $t trips';
  static const speaks = 'Speaks';
  static const howManyGuideDays = 'How many days?';
  static const estimated = 'Estimated';
  static const requestGuide = 'Request this guide';
  static const requested = 'Request sent';
  static const requestedBody = 'Request sent. The guide will reply soon.';

  // album
  static const album = 'Your album';
  static const albumBody = 'Your trip, sorted by the places you stood.';
  static const albumEmpty = 'Visit a place and its photos collect here.';

  // ---------------------------------------------------------------- live data
  // auth
  static const forgotSentFallback = 'If that email is registered, a reset code has been sent.';
  static const resetPassword = 'Set new password';
  static const resetCode = 'Reset code';
  static const newPassword = 'New password';
  static const passwordResetTitle = 'Password changed';
  static const passwordResetBody = 'Log in with your new password.';

  // places, wishlist, passport
  static const checkedIn = 'Checked in. Stamp added to your passport.';
  static String savedToWishlist(String name) => 'Saved $name to Wishlist';
  static const removedFromWishlist = 'Removed from Wishlist';
  static const nearbySpots = 'Nearby spots';
  static const youPending = 'You (waiting to sync)';
  static const traveller = 'Traveller';
  static const reviewQueued = 'Saved. Your review will post when you are online.';
  static const essentialsOffline = 'Offline reference list. Add a Google Maps key for live results.';
  static String hiddenFound(int n) => n == 1 ? '1 hidden spot' : '$n hidden spots';
  static const stageRejected = 'Not approved';
  static const stampsLabel = 'Stamps';
  static const explorer = 'Explorer';

  // sync
  static const stillOffline = 'Still offline. We will try again soon.';
  static const allSynced = 'Everything is synced';
  static String queuedItems(int n) => n == 1 ? '1 check-in or review waiting' : '$n check-ins or reviews waiting';

  // guides & bookings
  static const noGuides = 'No guides listed for this region yet.';
  static String tripsDone(int n) => '$n trips';
  static String bookingConfirmed(String code) => 'Booked · $code';
  static const myBookings = 'My bookings';
  static const myBookingsHint = 'Guides and expeditions you reserved';
  static const noBookings = 'Bookings you make show up here.';
  static const cancelBooking = 'Cancel booking';
  static String cancelBookingBody(String code) => 'Cancel booking $code? The guide or operator is told right away.';
  static const bookingCancelled = 'Booking cancelled.';
  static String bookingKind(String type) => type == 'guide' ? 'Guide booking' : 'Experience booking';
  static String bookingStatus(String status) => switch (status) {
        'pending' => 'Pending',
        'confirmed' => 'Confirmed',
        'completed' => 'Completed',
        'cancelled' => 'Cancelled',
        _ => status,
      };
  static String guestCount(int n) => n == 1 ? '1 guest' : '$n guests';

  // trips
  static const rerouted = 'Route updated.';
  static const rerouteSuggested = 'Conditions changed on this route. Tap Re-route for a safer plan.';
  static const planNeedsNetwork = 'Planning a trip needs a connection. Try again when you are online.';
  static const plannerRegionsHint = 'Trips are planned in regions where every stop is verified.';
  static const joinTrip = 'Join a group trip';
  static const join = 'Join';

  // family share & group
  static const shareWithHint = 'e.g. Ammi, Abbu, my brother';
  static const notSharing = 'You are not sharing your location on this trip.';
  static String shareCodeLabel(String code) => 'Share code: $code';
  static String lastSent(String time) => 'Last sent at $time';
  static const sendShareCode = 'Send the code';
  static String shareCodeText(String code) => 'Follow my trip live on Unmapped. Share code: $code';
  static String memberRole(String role) => role == 'owner' ? 'Organiser' : 'Member';
  static const inviteHint = 'Create a code and send it to the people going with you.';
  static const createInvite = 'Create invite code';

  // album
  static const addPhoto = 'Add photo';
  static const photoLink = 'Photo link';
  static const photoLinkHint = 'https://…';
  static const caption = 'Caption';

  // experiences
  static const noExperiences = 'No experiences match these filters.';
  static const duration = 'Duration';
  static const nights = 'Nights';
  static const rating = 'Rating';
  static const category = 'Category';
  static const highlights = 'Highlights';
  static const hiddenIncludedBody = 'This package visits spots that Unmapped moderators have verified.';

  // ------------------------------------------------------------ trip companions
  // shared expenses ("hisaab")
  static const expenses = 'Expenses & split';
  static const expensesTitle = 'Trip hisaab';
  static const expensesBody = 'Who paid, who owes, and the fewest payments to settle up.';
  static const addExpense = 'Add expense';
  static const expenseTitle = 'What was it for?';
  static const expenseTitleHint = 'e.g. Petrol at Mingora, Dinner at Kalam';
  static const amountPkr = 'Amount (Rs)';
  static const paidBy = 'Paid by';
  static const splitBetween = 'Split equally between';
  static const note = 'Note (optional)';
  static const noExpenses = 'No expenses yet. Add the first one and Unmapped will keep the hisaab.';
  static const totalSpent = 'Spent so far';
  static String ofBudget(String budget) => 'of $budget planned';
  static String perPerson(String amount) => '$amount per person';
  static const overBudget = 'Over the planned budget';
  static const balances = 'Balances';
  static const settleUp = 'Settle up';
  static const allSettled = 'All settled. Nobody owes anything.';
  static String pays(String from, String to) => '$from pays $to';
  static const markPaid = 'Mark paid';
  static const paidVia = 'Paid via';
  static String settledText(String from, String to, String amount) => '$from paid $to $amount';
  static const youAreOwed = 'You get back';
  static const youOwe = 'You owe';
  static const youAreSquare = "You're all square";
  static const byCategory = 'Where the money went';
  static const deleteExpense = 'Delete expense';
  static const deleteExpenseBody = 'This removes it from everyone’s hisaab.';
  static const expenseAdded = 'Expense added';
  static const settlementSaved = 'Payment recorded';
  static const settlement = 'Settlement';
  static const pickOne = 'Pick at least one person';
  static const amountInvalid = 'Enter an amount in rupees';
  static String paidByLine(String name, String date) => 'Paid by $name · $date';
  static const shareSummary = 'Share hisaab';
  static String hisaabText(String title, String lines) => 'Hisaab for $title (Unmapped)\n$lines';
  static const expenseCategoryLabels = {
    'fuel': 'Fuel',
    'food': 'Food',
    'stay': 'Stay',
    'transport': 'Transport',
    'tickets': 'Tickets',
    'guide': 'Guide',
    'shopping': 'Shopping',
    'other': 'Other',
    'settlement': 'Settlement',
  };
  static const settleMethodLabels = {
    'cash': 'Cash',
    'jazzcash': 'JazzCash',
    'easypaisa': 'Easypaisa',
    'bank': 'Bank',
  };

  // readiness
  static const readiness = 'Ready to go?';
  static const readinessTitle = 'Trip readiness';
  static const verdictGo = 'Good to go';
  static const verdictCaution = 'Go with care';
  static const verdictNoGo = 'Do not travel';
  static const whatWeChecked = 'What we checked';
  static const packingList = 'Packing list';
  static String packedCount(int done, int total) => '$done of $total packed';
  static const essential = 'Essential';
  static const safetyTips = 'Stay safe';
  static const resetPacking = 'Untick all';
  static const readinessNoForecast = 'No forecast yet for these dates. Check again 2 to 3 days before you leave.';
  static String coldest(String t) => 'Coldest: $t';
  static const snowExpected = 'Snow expected';
  static const checkReroute = 'Re-route around it';

  // prayer times
  static const prayerTimes = 'Prayer times';
  static const prayerBody = 'Worked out on your phone for where you will be. No signal needed.';
  static const prayerMethod = 'Karachi method · Hanafi Asr · PKT';
  static const qibla = 'Qibla';
  static String qiblaBearing(String deg) => '$deg° from north';
  static String nextPrayer(String name, String time) => 'Next: $name at $time';
  static const noStopsForPrayer = 'Add stops to this trip to see prayer times.';
  static const prayerNames = {
    'fajr': 'Fajr',
    'sunrise': 'Sunrise',
    'dhuhr': 'Zuhr',
    'asr': 'Asr',
    'maghrib': 'Maghrib',
    'isha': 'Isha',
  };

  // achievements
  static const achievements = 'Achievements';
  static const achievementsBody = 'Badges for exploring, finding hidden spots and helping others.';
  static String badgesEarned(int n, int total) => '$n of $total badges';
  static String toNextLevel(int n, String level) => '$n more ${n == 1 ? 'badge' : 'badges'} to $level';
  static const maxLevel = 'Highest level reached';
  static const badgeGroups = {
    'explore': 'Explorer',
    'hidden': 'Hidden spots',
    'community': 'Community',
    'planning': 'Planning',
  };
  static const earned = 'Earned';
  static String progressOf(int p, int t) => '$p / $t';
}
