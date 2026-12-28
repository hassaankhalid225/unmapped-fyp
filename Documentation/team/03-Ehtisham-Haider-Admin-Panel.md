# Ehtisham Haider: Admin Panel

**Project:** Unmapped, a travel app that finds and verifies places missing from maps
**Role:** web admin panel
**Live link:** https://unmapped-admin.92-5-11-155.sslip.io
**Status (28 Dec 2026):** live prototype with 14 pages, running on sample data. It is not connected to the main database yet.

## 1. Purpose

The AI in our project suggests new places. A suggestion can be wrong, duplicated or unsafe, so a person must check it. The admin panel is designed for that work:

- check, approve or reject suggested places
- manage places, routes and services
- publish safety alerts
- manage users, reports and payments
- keep a record of every important action

## 2. Summary

| Item | Value |
|---|---|
| Pages | 14 |
| Language | TypeScript |
| Framework | Next.js 15, React 19 |
| Code size | 50 files, about 13,700 lines, including 1,777 lines of sample data |
| Data storage | The browser (localStorage) |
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
Page  ->  Shared store (React Context)  ->  Browser storage
                      |
                      +->  Audit log
```

1. The store loads the sample data when the panel first opens.
2. Every page reads from this one store.
3. When the admin makes a change, the store updates the data and adds an audit log entry for important actions.
4. The change is saved in the browser, so it is still there after a refresh.

**Folder structure**

| Folder | Content |
|---|---|
| `app/(admin)` | The 14 pages |
| `components` | Layout, maps, charts, tables, buttons |
| `components/providers` | Shared store and theme |
| `data` | Sample data |
| `schemas` | Form checking rules |
| `services` | Prepared code for the backend connection |
| `lib` | Menu, roles and permissions |

## 5. Pages and features

### Command center
| Page | Features |
|---|---|
| **Dashboard** | Eight summary cards, charts, recent activity, active alerts, service status |

### Discovery and catalog
| Page | Features |
|---|---|
| **Tourist Spots** | Search, filter, sort, add, edit and delete places; table and map |
| **Verification Queue** | Evidence, satellite map, duplicates, five-point checklist, approve, reject, merge |
| **Destination Management** | Opening hours, fees, access, seasons, nearby facilities |
| **Routes & Itineraries** | Routes on a map, road restrictions, notes on trip plans |
| **Restaurants & Services** | Restaurants, hotels, fuel, hospitals, rescue posts and mechanics |

### Safety and operations
| Page | Features |
|---|---|
| **Safety & Hazards** | Publish landslide, snow, flood or road alerts with severity and end time |
| **Users & Groups** | View and suspend users; view groups and journeys |

### Intelligence and quality
| Page | Features |
|---|---|
| **AI / ML Monitoring** | One card for each model and pipeline step, with sample figures |
| **Data Quality** | Completeness score for each place, and a button to fix the record |
| **Ratings & Reports** | Review user complaints and reported content |

### Finance and governance
| Page | Features |
|---|---|
| **Payments** | Sample transactions and refund status; no card numbers |
| **Audit Logs** | Who did what and when, with a date filter |
| **Settings** | Admin accounts, permissions, platform settings, reset of the sample data |

**On every page:** search, notifications, and light and dark themes.

## 6. How the main features work

### Approving a place
All **five checks** must be complete:

1. Two independent sources, or one confirmation from a local guide
2. Location checked on satellite images, within 200 m
3. Safety level chosen: A, B or C
4. Season and winter or monsoon limits checked
5. Not military, private or unsafe land

If one is missing, the panel refuses the approval and shows a message. If all are complete, the place becomes a verified spot and the decision goes to the audit log.

### Publishing a hazard alert
1. The admin enters the type, location, severity and end time.
2. The panel measures the distance from the hazard to each place. The danger radius is 300 m by default.
3. After publishing, it lists the affected places and marks nearby routes as "Hazard Impacted".

### Checking data quality
Each place gets a score from **eight checks**: coordinates, images, description, safety level, season, visit time, access notes and rating.

### Protecting user privacy
To view a journey's location, the admin must write a reason of at least eight characters. The access is recorded in the audit log.

### Checking forms
Wrong data is refused. For example, coordinates outside Pakistan are not accepted.

## 7. Roles

| Role | Access |
|---|---|
| Super Admin | Everything, including admin accounts, settings and refunds |
| Admin | Places, hazards, routes, users and audit logs; can view payments |
| Moderator | Verification, data quality and reports; can only view places and hazards |

These rules are written in the code. This version has no login, so it always opens as Super Admin.

## 8. What we chose, and what we did not

| We used | Not used | Reason |
|---|---|---|
| Next.js | Plain React website | Routing is built in, and server features are ready for later |
| TypeScript | JavaScript | Finds many mistakes before running |
| Tailwind CSS + Radix UI | Ready-made admin template | Our own design, with accessible controls |
| React Context | Redux | Simpler, and enough for one shared store |
| Leaflet | Google Maps | Free, and works with OpenStreetMap |
| Zod | Manual checks | Rules for a form stay in one place |
| Sample data first | Database from the first day | All screens could be built and shown early |

## 9. What was tested

- All 14 pages open without errors.
- A place cannot be approved with an incomplete checklist.
- With all five checks complete, the place becomes verified and stays saved after a refresh.
- Type checking and the production build pass.

## 10. Current limits

- All users, payments, charts, alerts and suggestions are **sample data**.
- The scores on the AI / ML page are samples, **not our model results**.
- Changes stay in one browser. They do not reach the mobile app or other devices.
- There is no login in this version.

## 11. Next steps

1. Add a secure login.
2. Connect the pages to our FastAPI backend. It already supports suggestions, places, hazards, bookings, users and audit logs.
3. Replace the sample data with real data.
4. Make approved places appear in the mobile app.

## 12. Questions you may be asked

**Is this data real?**
No, it is sample data. Most place names are real, but users, payments and scores are not.

**Why is there no login?**
This is a prototype with sample data only. A login will be added before we connect real data.

**If you approve a place, does it appear in the app?**
Not yet. The backend already supports approval, and connecting this panel is the next step.

**Why do you need a person if you have AI?**
AI can make mistakes, and a wrong or unsafe place can put a traveller in danger.

**Where are the changes saved?**
In the browser's localStorage. After the backend connection, they will be saved in PostgreSQL.

## 13. What is new in this part

- It is a **checking system for AI suggestions**, not only a data table.
- A place cannot be approved until its sources, location, safety, season and land rights are checked.
- A hazard alert is linked to the places and routes near it.
- Viewing a user's journey needs a written reason, which is recorded.
