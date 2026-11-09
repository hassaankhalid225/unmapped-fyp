# Design System — Unmapped

> **Current mobile direction (2026-11-09): Theme A, "Teal and marigold".** Teal is the action colour, marigold marks discovery and the main journey action (always with ink text), illustrated valley scenes stand in for photos, and each stop is a roadside milestone. Type is Bricolage Grotesque + Hanken Grotesk. Colour tokens are in `design-tokens.json`. Sections below that name pine, ember or Plus Jakarta Sans describe the old direction, which the admin panel still uses.

Tokens: [`design-tokens.json`](design-tokens.json) (source of truth) → Flutter `lib/core/theme/*`, Admin `tailwind.config.ts`.

## 1. Direction: "Topographic explorer"
Calm, outdoorsy and trustworthy. **Pine green** is the brand and the action colour. **Ember orange** is reserved for *discovery*: hidden spots and the Re-route button. Ember never appears on ordinary UI, so it always means "something special". Surfaces are light and quiet so the map and photos carry the colour.

## 2. Colour usage
| Token | Use | Never |
|---|---|---|
| pine | primary buttons, selected chips, links, nav indicator | large background fills except hero cards |
| ember | Hidden badge, hidden-spot pin ring, Re-route FAB | errors, generic buttons |
| glacier | info alerts, water categories | primary actions |
| semantic success/warning/danger | credibility pill, hazard banners, validation | decoration |
| day palette | itinerary polylines + day chips | anything else |

Contrast (computed): ink on mist 16.4:1 · slate on mist 6.8:1 · white on pine 8.2:1 — all WCAG AA. White on ember is only **3.0:1**, so ember carries icons and bold badge labels that are always paired with an icon, never body text.

## 3. Typography
Plus Jakarta Sans (Latin). Urdu text falls back to the system Nastaliq/Naskh font and is rendered RTL. Use `tabular-nums` for times, money and distances.

## 4. Layout & spacing
4-pt scale (`xs 8 · sm 12 · md 16 · lg 20 · xl 24`). Screen side padding is 16. Cards have 16 radius and a 1 px `line` border with no shadow. Bottom sheets have 24 top radius. Minimum tap target is 48.

## 5. Components
| Component | Anatomy | States |
|---|---|---|
| **Primary button** | 52 h, radius 12, label 15/700, optional leading icon | default, pressed, disabled, loading (spinner) |
| **Hidden badge** | ember pill, ✦ icon + "Hidden spot" (compact = icon only) | — |
| **Credibility pill** | tinted pill, ✓ icon + % (≥80 success, ≥60 warning, else danger) | — |
| **Stop card** | travel leg line (🚗 35 min · 18 km) → card: 104×112 image + number dot (day colour) · title · badges · time range · lock toggle | default, locked (pine lock), pressed |
| **Day chip** | ChoiceChip with day-colour dot + "Day 2 · Sat, 13 Jun" | selected (day colour 18 % tint) |
| **Map pin** | 34 px circle, day colour, white number. Hidden = 3 px ember ring. Dimmed 45 % when not the selected day | — |
| **Alert banner** | severity-tinted container, ⚠ icon, title (+N more) | info / warning / danger |
| **Re-route sheet** | title, segmented (Whole trip / Day N), "How much to keep" slider 0–100 % (5 steps), lock hint, ember CTA | — |
| **Empty / error / loading** | icon 48–56, message, optional action | — |

## 6. Iconography
Material Symbols Rounded. Category icons: viewpoint `landscape` · lake `water` · waterfall `water_drop` · meadow `grass` · trail `hiking` · heritage `account_balance` · religious `mosque` · food `restaurant` · market `storefront` · park `park` · adventure `paragliding`.

## 7. Motion
150 ms for state changes and 250 ms for sheets/page transitions, standard easing. Maps animate camera fits. No decorative motion on low-end devices.

## 8. Accessibility
Semantics labels on map pins ("Stop 2, Zero Point, hidden spot"). Never encode meaning with colour alone: hidden spots have an icon *and* a label. Support system font scaling to 130 % without clipping.
