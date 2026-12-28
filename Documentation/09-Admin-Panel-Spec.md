# Admin Panel Specification (Next.js)

> **Changed on 2026-12-28:** `apps/admin` is now a demo prototype with no login, on sample data (see its README). This page describes the earlier backend-connected panel (git commit `c705126`) and is the target for the backend connection.

## Roles
| Role | Can |
|---|---|
| moderator | dashboard, verification queue, places, hazards |
| admin | + users (role/suspend), audit log |

Login checks the JWT `role` claim. Travellers are refused.

## Screens & Architecture
Live production deployment: `https://unmapped-admin.92-5-11-155.sslip.io`. Standalone Next.js 15 Docker container connecting to live FastAPI backend.

| Route | Purpose | Key actions | API |
|---|---|---|---|
| `/login` | sign in | Role-checked authentication | `POST /auth/login` |
| `/dashboard` | KPIs, 30-day analytics & bookings | Interactive SVG scrubbing chart, revenue area curve, gauges, activities table | `GET /admin/stats`, `GET /admin/analytics`, `GET /admin/bookings` |
| `/candidates` | verification queue | approve (edit name, category, safety, access, months) · reject with reason · open on OSM | `GET /admin/candidates`, `POST …/approve`, `POST …/reject`, `POST …/merge` |
| `/places` | browse/search all places | paginate, search, view credibility & status | `GET /admin/places` |
| `/hazards` | active alerts + create | publish point/corridor alert with presets, expire | `GET /hazards/active`, `POST /admin/hazards`, `POST …/expire` |
| `/users` | user management | change role (`traveller`, `moderator`, `admin`), suspend/reactivate | `GET/PATCH /admin/users` |
| `/audit` | audit trail | immutable event log | `GET /admin/audit-logs` |

## Dashboard Architecture (WeEats High-End Pattern)
1. **Sidebar Navigation**:
   - Official Unmapped mountain compass emblem & branding.
   - User Profile Card with avatar, role badge (`Super Admin`), and settings shortcut.
   - Active dark pill state (`bg-[#18181b]`) with live notification count badges.
2. **Top Navigation Bar (`TopHeader`)**:
   - Dynamic page title, rounded search bar, and notification bell with active ping dot badge.
3. **Row 1 — Top Summary & Spot Gauges**:
   - 3-column metric cards: Total Places, Total Revenue, New Customers with percentage growth indicators.
   - Spot Performance card with 3 circular SVG progress gauges (`82% Total Order Completed`, `10% Total Delivery Return`, `40% Total Delivery Cancel`).
4. **Row 2 — Interactive Analytics & Charts**:
   - Dual-line SVG analytics chart with mouse-scrubbing tooltips across Days 01–30, region filtering (All, Swat, Murree), timeframe (Monthly, Weekly), and status toggle.
   - Revenue Profile interactive area curve with timeframe switcher (Monthly, Quarterly) and hover tooltips.
5. **Row 3 — Order & Booking Activities Table**:
   - Text search, status filter dropdowns, column sort toggles (`⇅`), row checkboxes & multi-select banner.
   - Browser print action (`window.print()`).
   - RFC 4180 CSV export (`unmapped_order_activities.csv`).
   - Column visibility toggle menu.

## Moderation workflow (hidden spots)

```mermaid
stateDiagram-v2
  [*] --> new: ML pipeline / user submission
  new --> approved: moderator verifies (photo, guide, map check)
  new --> rejected: fake / unsafe / duplicate
  new --> merged: same as existing place
  approved --> [*]: becomes verified Place (shown in itineraries)
```

**Approval checklist** (show it in the UI next to the approve button):
1. At least 2 independent sources **or** 1 field/guide confirmation.
2. Pin within 200 m on satellite imagery.
3. Safety tier set. Tier C needs a written access note.
4. Season months set, where the place is snow-bound or monsoon-risky.
5. Not private property and not a restricted or military area.

## Security
- The token is kept in an httpOnly, SameSite=Lax cookie. Mutations are Server Actions, so the token never reaches client JS.
- Every mutation is written to `audit_logs` by the backend.

## Backlog
Map-based hazard drawing (polygons/lines, MapLibre), bulk candidate import UI, place editing form with photos, charts on dashboard.
