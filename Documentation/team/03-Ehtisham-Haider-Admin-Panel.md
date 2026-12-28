# Ehtisham Haider: Admin Panel

**Project:** Unmapped
**Role:** web admin panel for checking places and managing the platform
**Status (28 Dec 2026):** working prototype with 14 pages, running on sample data. It is not connected to the live database yet.

## 1. Purpose

The AI suggests places, but a suggestion can be wrong or unsafe. The admin panel shows how a person **checks, approves or rejects each one**, and how the platform is managed.

## 2. Technology

| Part | Technology |
|---|---|
| Framework | Next.js 15 (App Router) |
| Language | TypeScript |
| Interface | React 19, Tailwind CSS, Radix UI |
| Maps | Leaflet with street and satellite views |
| Charts | Recharts |
| Tables | TanStack Table |
| Forms and validation | React Hook Form, Zod |
| Storage in this version | The browser (localStorage) |

## 3. Architecture

```
Pages -> shared store (React Context) -> sample data + browser storage
```

- Each page reads from one **shared store**, so a change on one page appears on the others.
- Every important action also adds an entry to the panel's audit log.
- Forms are checked with Zod before anything is saved.
- A separate service layer is prepared for the backend connection.

## 4. Pages and features

| Page | What the admin can do |
|---|---|
| Dashboard | See totals, charts, recent activity and active alerts |
| Tourist Spots | Search, filter, add, edit and delete places, in a table or on a map |
| Verification Queue | Check AI suggestions with evidence, map and checklist |
| Destination Management | Edit opening hours, fees, access and seasons |
| Routes & Itineraries | View routes on a map, add restrictions, review plans |
| Restaurants & Services | Manage restaurants and facilities along routes |
| Safety & Hazards | Publish alerts and preview which places are affected |
| Users & Groups | View and suspend users; view journeys after giving a reason |
| AI / ML Monitoring | See a card for each model, with sample figures |
| Data Quality | Find incomplete records and fix them |
| Ratings & Reports | Review reported content |
| Payments | View sample transactions and refunds |
| Audit Logs | See who changed what, and when |
| Settings | Admin roles, permissions and platform settings |

It also has global search, notifications, and light and dark themes.

## 5. How a place is approved

A place can be approved only when **all five checks** are complete:

1. Two independent sources, or one confirmation from a local guide
2. Location checked on satellite images, within 200 m
3. Safety level chosen: A, B or C
4. Season and winter or monsoon limits checked
5. Not military, private or unsafe land

The place then becomes a verified spot, and the decision is recorded. A rejection needs a reason, and duplicates can be merged.

## 6. What we chose, and what we did not

| We used | Not used | Reason |
|---|---|---|
| Next.js | Plain React website | Page routing and server features are built in |
| TypeScript | JavaScript | Finds mistakes before running |
| Tailwind CSS + Radix UI | A ready-made admin template | Own design, with accessible controls |
| Leaflet | Google Maps | Free, and works with OpenStreetMap |
| Sample data in this version | Direct database connection | All screens could be built and shown first |

## 7. Current limits

- All numbers are **sample data**, including the model scores on the AI / ML page. They are not our results.
- Approving a place here does not change the mobile app yet.
- There is no login in this version. One must be added before the panel is connected to real data.

## 8. Next steps

1. Add a secure login.
2. Connect each page to the FastAPI backend. It already has endpoints for candidates, places, hazards, bookings, users and audit logs.
3. Replace sample figures with real data.

## 9. What is new in this part

- It is a **checking system for AI suggestions**, not only a data table.
- A place cannot be approved until safety, season, location and land rights are all checked.
- A hazard alert shows which nearby places it affects before it is published.
