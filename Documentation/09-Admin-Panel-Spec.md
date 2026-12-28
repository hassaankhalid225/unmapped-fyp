# Admin Panel Specification (Next.js)

The panel is `Code Base/apps/admin`; its README lists the structure and what reaches the mobile app. Live: `https://unmapped-admin.92-5-11-155.sslip.io`.

## Roles
| Role in the backend | Name in the panel | Can |
|---|---|---|
| admin | Super Admin | everything |
| moderator | Moderator | verification queue, data quality, reviews; can view spots, services and alerts |

Travellers are refused at login. The backend checks the role again on every request. It sends a moderator no users, trips, bookings or audit log, and only the first name of a reviewer.

A new staff member first registers in the mobile app. An administrator then adds their email under Settings, and they sign in to the panel with the same password.

## Pages and API
The panel reads everything with `GET /admin/panel/state` and writes with these calls:

| Page | Writes |
|---|---|
| Tourist Spots, Destinations, Data Quality | `POST /admin/panel/places`, `PATCH /admin/panel/places/{id}`, `DELETE /admin/places/{id}` (deactivates) |
| Verification Queue | `PUT /admin/panel/records/candidate/{id}` (checklist, moderator, history), `POST /admin/candidates/{id}/approve`, `/reject`, `/merge` |
| Safety & Hazards | `POST /admin/panel/hazards`, `PATCH /admin/panel/hazards/{id}` |
| Users & Groups | `PATCH /admin/users/{id}` |
| Ratings & Reports | `PATCH /admin/panel/reviews/{id}` (a rejected review is hidden in the app) |
| Payments | `PATCH /admin/bookings/{id}`. The app has no online payment, so this page shows bookings |
| Services, Routes, Itineraries, platform settings | `PUT /admin/panel/records/{kind}/{key}` |
| Settings: staff | `POST /admin/panel/staff`, `PATCH /admin/users/{id}` |
| Dashboard, AI / ML, Audit Logs | read only (`GET /admin/ml/models`, `GET /ready`) |

`admin_records` (kind, key, JSON data) stores what the core tables have no column for. A save merges into the stored record, so two people editing different fields do not overwrite each other.

## Severity of alerts
| Panel | Backend | Effect |
|---|---|---|
| Low | info | shown |
| Medium | warning | shown |
| High, Critical | danger | shown, and spots inside the danger radius are left out of trips |

The radius is set under Settings (default 300 m, allowed 50 to 5,000 m).

## Moderation workflow (hidden spots)

```mermaid
stateDiagram-v2
  [*] --> new: ML pipeline / user submission
  new --> in_review: checklist started or evidence requested
  in_review --> approved: all five checks done
  in_review --> rejected: fake / unsafe
  in_review --> merged: same as existing place
  approved --> [*]: becomes verified Place (shown in the app)
```

**Approval checklist** (the panel refuses approval until all five are done):
1. At least 2 independent sources **or** 1 field/guide confirmation.
2. Pin within 200 m on satellite imagery.
3. Safety tier set. Tier C needs a written access note.
4. Season months set, where the place is snow-bound or monsoon-risky.
5. Not private property and not a restricted or military area.

## Security
- Tokens are kept in httpOnly, SameSite=Lax cookies, sent only over HTTPS on the server.
- An expired session is renewed once, and requests that expire together share that renewal, because the backend ends all sessions when an old refresh token is used again.
- Every write is recorded in `audit_logs`, except checklist drafts.
- A traveller's live location is never sent to the panel.

## Backlog
Drawing hazard areas on the map, services and routes in the mobile app, bulk candidate import.
