# Admin Panel Specification (Next.js)

## Roles
| Role | Can |
|---|---|
| moderator | dashboard, verification queue, places, hazards |
| admin | + users (role/suspend), audit log |

Login checks the JWT `role` claim. Travellers are refused.

## Screens
| Route | Purpose | Key actions | API |
|---|---|---|---|
| `/login` | sign in | — | `POST /auth/login` |
| `/dashboard` | KPIs | — | `GET /admin/stats` |
| `/candidates` | verification queue, highest credibility first | approve (edit name, category, safety, access, months) · reject with reason · open on OSM | `GET /admin/candidates`, `POST …/approve`, `POST …/reject` |
| `/places` | browse/search all places | paginate, search | `GET /admin/places` |
| `/hazards` | active alerts + create | publish point alert, expire | `GET /hazards/active`, `POST /admin/hazards`, `POST …/expire` |
| `/users` | user management | change role, suspend/reactivate | `GET/PATCH /admin/users` |
| `/audit` | audit trail | — | `GET /admin/audit-logs` |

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
