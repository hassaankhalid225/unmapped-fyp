# Unmapped: Admin panel (Next.js 15)

The team's 14-page panel, connected to the live backend. Staff sign in with their Unmapped account; only administrators and moderators can enter. Changes are saved in PostgreSQL, so every device and the mobile app see the same data.

```bash
npm ci
cp .env.example .env.local      # API_URL points at the backend
npm run dev                     # http://localhost:3000
npm run typecheck && npm run build
```

## How data moves
```
Page -> store (shows the change at once) -> /api/backend/* on this server -> FastAPI /admin/* -> PostgreSQL <- mobile app
```
- The login tokens stay in httpOnly cookies. Browser code never sees them.
- Saves run one after another. When none are waiting, the store reads the database again, so the panel always ends up showing what is really stored. It also reads again every 30 seconds.
- If a save fails, the panel says "Not saved" with the reason and goes back to the stored data.

## What reaches the mobile app
| Panel change | In the app |
|---|---|
| Spots: name, description, place on the map, category, photo, safety tier, visit time, fee, best months, status | Yes. Only "Verified" spots are shown |
| Approve a candidate | Yes, as a new verified spot |
| Alerts: publish, pause, resolve | Yes. High and Critical alerts also remove nearby spots from trips |
| Danger radius (Settings) | Yes, in trip planning |
| Reject a review | Yes, it is hidden |
| Booking status, suspend a user | Yes |
| Spot notes (city, access, safety and season notes, opening hours, nearby lists), services, highway routes, itinerary notes, other settings | No. Saved in the database, but the app has no screen for them |

Spots must lie inside a region the app covers (Swat and Malam Jabba, Murree and Galiyat).

## Structure
```
src/
  app/(admin)/                 14 pages
  app/login/ · app/api/auth/   sign in and sign out
  app/api/backend/             forwards requests to the backend's /admin/* with the login token
  middleware.ts                sends visitors without a session to /login
  components/providers/        store (state, actions, saving) and theme
  lib/panel-state.ts           database fields <-> panel fields (single source of truth)
  lib/constants.ts             sidebar items, role labels, permissions (single source of truth)
  data/sample-data.ts          starting rows for services and highway routes, marked as samples
  schemas/ · types/            form validation (Zod) and types
```
