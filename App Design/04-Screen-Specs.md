# Screen Specifications (mobile)

Each spec lists **purpose · layout (top → bottom) · data · states**. Wireframes are text-first. Visual mockups will be produced from these specs.

## S1 Splash
Full pine background, white pin logo + "Unmapped". Shown only while the session restores (< 1 s).

## S2 Onboarding (3 pages)
Skip (top-right) · 160 px circle illustration (pineLight, icon) · headline · body · dots · Continue / Get started.
Copy: `AppStrings.onboardingTitles/Bodies`.

## S3 Login / S4 Register
Logo, app name, tagline → title → fields (email, password with eye toggle / name, email, password + rule helper) → error text → primary button → switch link. Validation inline. Server error under the fields.

## S5 Explore (tab 1)
"Salam, {first name}" (body) / "Where to next?" (headline) → **Hero card** (pine, "Plan a trip" + tagline + ember arrow) → "Regions" list cards (terrain icon, name, chevron → preselect region in S6) → Emergency numbers expandable card (works offline). Pull-to-refresh.

## S6 Plan trip
App bar "Plan a trip". Sections: Starting point (card + "Use my location") · Destination (region chips) · Days stepper (1–10) + Start date button · Pace segmented · Interests filter chips (11) · Budget segmented · Travelling by dropdown. Sticky bottom **Start my journey** (disabled until valid).
Loading state: full-screen spinner + "Finding hidden spots and building your plan…".

## S7 Itinerary ★ key screen
- Collapsing **map** (42 % height): all days, the selected day bold, numbered pins, hidden pins with ember ring, OSM attribution. Action: ⤓ download (filled ✓ when offline).
- **Summary bar:** distance · driving time · hidden count (ember) · budget PKR.
- **Alerts banner** (if any).
- **Day chips** (horizontal): colour dot + "Day N · date".
- Weather line for the day.
- **Stop cards** with a travel leg above each (see Design System §5). Tap opens S8. Lock toggles keep.
- Floating **Re-route** (ember) → sheet (Design System §5). Busy overlay during re-route.
States: loading, error with retry, empty day ("No stops this day — try Re-route."), offline (served from cache).

## S8 Place detail
Hero image (or category placeholder) → badges (Hidden, credibility, Safety tier) → name (+ Urdu name RTL) → rating → description → facts card (Best season, Access x/5, Typical visit, Entry fee) → buttons **Navigate** (outlined) / **I visited** (filled). Check-in feedback snackbar (success / queued offline / too far).

## S9 My trips (tab 2)
List cards: title, date · days, offline ✓ icon. FAB "Plan a trip". Empty state illustration + copy.

## S10 Profile (tab 3)
Avatar initial, name, email → card: Sync offline check-ins · Support · Log out. (Backlog: preferences, theme, language, delete account.)

## Admin screens
See `Documentation/09-Admin-Panel-Spec.md`.

## Phase-2 screens (not in MVP)
Family share (consent screen, live view), Group trip (members, shared plan), Guide marketplace, Album by place (on-device grid grouped by visited place), Spot submission, Review.
