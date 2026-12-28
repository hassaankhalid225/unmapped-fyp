# Ehtisham Haider: Admin Panel

**Project:** Unmapped, a travel app that finds and verifies places missing from maps
**Role:** web admin panel
**Live link:** https://unmapped-admin.92-5-11-155.sslip.io
**Status (28 Dec 2026):** 14 pages with a login, connected to the same database as the mobile app.

## 1. Purpose

The AI in our project suggests new places. A suggestion can be wrong, duplicated or unsafe, so a person must check it. The admin panel is made for that work:

- check, approve or reject suggested places
- manage tourist spots
- publish safety alerts
- manage users, reviews and bookings
- keep a record of every change

## 2. Summary

| Item | Value |
|---|---|
| Pages | 14, plus the login page |
| Language | TypeScript |
| Framework | Next.js 15, React 19 |
| Code size | 57 files, about 12,700 lines |
| Data storage | PostgreSQL, through our FastAPI backend |
| Hosting | Docker container on our server, with HTTPS |

## 3. Technology

| Need | Technology |
|---|---|
| Pages and routing | Next.js (App Router) |
| Styling | Tailwind CSS |
| Buttons, menus, dialogs | Radix UI |
| Icons | Lucide |
| Maps | Leaflet, with street and satellite views |
| Charts | Recharts |
| Tables with sorting and pages | TanStack Table |
| Forms | React Hook Form |
| Form checking | Zod |

## 4. Architecture

```
Page -> Shared store -> Panel server -> FastAPI backend -> PostgreSQL <- Mobile app
```

1. After login, the store reads all data from the backend.
2. Every page reads from this one store.
3. When the admin makes a change, the page shows it at once and sends it to the backend.
4. The backend checks the role, saves the change in PostgreSQL and writes an audit log entry.
5. The store then reads the database again. It also does this every 30 seconds, so changes made on another device appear too.
6. If a save fails, the panel says "Not saved" with the reason.

**Folder structure**

| Folder | Content |
|---|---|
| `app/(admin)` | The 14 pages |
| `app/login`, `app/api` | Login, logout and the connection to the backend |
| `components` | Layout, maps, charts, tables, buttons |
| `components/providers` | Shared store and theme |
| `lib` | Menu, roles, and the mapping between database and page fields |
| `schemas` | Form checking rules |
| `data` | Sample rows for services and highway routes |

## 5. Pages and features

| Page | Features |
|---|---|
| **Dashboard** | Summary cards, charts, recent activity, active alerts, service status |
| **Tourist Spots** | Search, filter, sort, add, edit and delete places; table and map |
| **Verification Queue** | Evidence, satellite map, duplicates, five-point checklist, approve, reject, merge |
| **Destination Management** | Opening hours, fees, access, seasons, nearby facilities |
| **Routes & Itineraries** | Trips made in the app; highway routes with road restrictions |
| **Restaurants & Services** | Restaurants, hotels, fuel, hospitals, rescue posts and mechanics |
| **Safety & Hazards** | Publish, pause and resolve landslide, snow, flood or road alerts |
| **Users & Groups** | View and suspend users; view groups and journeys |
| **AI / ML Monitoring** | Which models are in use, and the newest AI suggestions |
| **Data Quality** | Completeness score for each place, and a button to fix the record |
| **Ratings & Reports** | Check app reviews; a rejected review is hidden in the app |
| **Payments** | Bookings made in the app: confirm, complete or cancel |
| **Audit Logs** | Who did what and when, with a date filter |
| **Settings** | Staff accounts, permissions, platform settings |

**On every page:** search, notifications, light and dark themes, and sign out.

## 6. What reaches the mobile app

| Change in the panel | In the app |
|---|---|
| Add, edit or delete a spot | Yes, if the spot is "Verified" |
| Approve a suggestion | Yes, as a new spot |
| Publish, pause or resolve an alert | Yes |
| Reject a review | Yes, it disappears |
| Change a booking, suspend a user | Yes |
| Services, highway routes, extra notes on a spot | Not yet. They are saved in the database, but the app has no screen for them |

## 7. How the main features work

### Login
Staff use the same account as in the app. The backend checks the password and role, and travellers are refused. The login token is kept in a cookie that page code cannot read.

### Approving a place
All **five checks** must be complete:

1. Two independent sources, or one confirmation from a local guide
2. Location checked on satellite images, within 200 m
3. Safety level chosen: A, B or C
4. Season and winter or monsoon limits checked
5. Not military, private or unsafe land

If one is missing, the panel refuses the approval. If all are complete, the place becomes a verified spot in the app.

### Publishing a hazard alert
1. The admin enters the type, location, severity and end time.
2. The alert appears in the app.
3. For a High or Critical alert, the trip planner leaves out every spot inside the danger radius (300 m by default).

### Checking data quality
Each place gets a score from **eight checks**: coordinates, images, description, safety level, season, visit time, access notes and rating.

### Checking forms
Wrong data is refused. For example, a new spot must be inside a region the app covers.

## 8. Roles

| Role | Access |
|---|---|
| Super Admin | Everything |
| Moderator | Verification, data quality and reviews; can view spots, services and alerts |

The backend checks the role again on every request, and does not send user, trip, booking or audit data to a moderator.

**To add a staff member:** the person first registers in the mobile app. The Super Admin then adds their email in Settings.

## 9. What we chose, and what we did not

| We used | Not used | Reason |
|---|---|---|
| Next.js | Plain React website | Routing is built in, and its server keeps the login token safe |
| TypeScript | JavaScript | Finds many mistakes before running |
| Tailwind CSS + Radix UI | Ready-made admin template | Our own design, with accessible controls |
| React Context | Redux | Simpler, and enough for one shared store |
| Leaflet | Google Maps | Free, and works with OpenStreetMap |
| Zod | Manual checks | Rules for a form stay in one place |
| One database for panel and app | A separate admin database | Nothing has to be copied between them |

## 10. What was tested

An automatic browser test made changes in the panel and checked them through the app's own API:

- Add, edit, approve and delete a spot
- Publish, pause and re-activate an alert
- Hide a review and show it again
- Complete a booking, suspend a user
- Data is still there after a refresh and on a second device
- Wrong passwords and traveller accounts are refused
- All 14 pages open without errors

## 11. Current limits

- Services and highway routes start with **sample rows**, and the app does not show them yet.
- The app covers two regions: Swat and Malam Jabba, and Murree and Galiyat.
- There are no online payments. The Payments page shows bookings.
- Model accuracy is not shown, because it has not been measured on field data yet.
- Of the platform settings, only the danger radius changes the app.

## 12. Questions you may be asked

**Is this data real?**
Spots, users, trips, bookings, reviews and alerts come from the live database. Services and highway routes start with sample rows.

**If you approve a place, does it appear in the app?**
Yes, the next time the app loads its places.

**Why do you need a person if you have AI?**
AI can make mistakes, and a wrong or unsafe place can put a traveller in danger.

**What if two people work at the same time?**
Each change is saved separately, and the panel reads the database again every 30 seconds.

**Can the admin see where a user is?**
No. Live location is shared only with the family contact the traveller chose. It is never sent to the panel.

## 13. What is new in this part

- It is a **checking system for AI suggestions**, not only a data table.
- A place cannot be approved until its sources, location, safety, season and land rights are checked.
- An alert published here changes trip plans in the app.
