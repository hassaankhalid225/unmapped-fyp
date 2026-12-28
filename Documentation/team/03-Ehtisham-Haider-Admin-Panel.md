# Ehtisham Haider: Admin Panel

**Project:** Unmapped
**Role:** web admin panel for checking places and running the platform
**Status (28 Dec 2026):** live on our server and connected to the live backend

## 1. Purpose

The AI suggests places, but a suggestion can be wrong or unsafe. The admin panel is where a person **approves or rejects each one**. Nothing reaches the app without this step.

## 2. Technology

| Part | Technology |
|---|---|
| Framework | Next.js 15 (App Router) |
| Language | TypeScript |
| Interface | React 19, Tailwind CSS |
| Data | Our FastAPI backend |
| Hosting | Docker container behind HTTPS |
| Size | About 2,200 lines of TypeScript |

## 3. Architecture

```
Browser -> Next.js server -> FastAPI backend -> PostgreSQL
```

- Pages are built on the **server**, which fetches the data.
- Changes use **Server Actions**, so the browser never calls the backend directly.
- The login token is in an **httpOnly cookie**, which JavaScript in the browser cannot read.
- Middleware sends visitors without a session to the login page.
- The panel has no database of its own. All rules are enforced by the backend.

## 4. Pages and features

| Page | What the admin can do |
|---|---|
| Login | Sign in. Travellers are refused |
| Dashboard | See verified places, places waiting for review, trips, users, check-ins, bookings, revenue, active alerts and a trips-per-day chart |
| Verification Queue | Review suggestions from the AI and from users, then approve or reject them |
| Places & Spots | Search all places; see category, credibility, safety and location |
| Hazard Alerts | Publish an alert with type, severity, location and end time; end an alert early |
| Bookings | See bookings, totals and commission; change their status |
| Users & Roles | Search users, change roles, suspend or reactivate (admin only) |
| Audit Logs | See who changed what, and when (admin only) |

## 5. How a place is approved

1. The ML pipeline or an app user suggests a place. Its status is **new**.
2. The moderator opens it in the queue and checks the evidence and the map.
3. **Approve:** set the name, category, safety level, access difficulty and best months. The place is published.
4. **Reject:** give a reason, for example fake, unsafe or duplicate.
5. The decision is saved in the audit log.

**Approval checklist**
- Two independent sources, or one confirmation from a guide or visit
- The map pin is within 200 m on satellite images
- The safety level is set
- The season is set where snow or monsoon is a risk
- It is not private, restricted or military land

## 6. Roles

| Role | Access |
|---|---|
| Moderator | Dashboard, queue, places, hazards, bookings |
| Admin | Everything above, plus users and audit logs |

## 7. How a hazard alert helps

The admin publishes, for example, a landslide alert with its location. The backend then keeps places near a danger alert out of new trip plans, and the app shows the warning.

## 8. Security

- Role check at login and again in the backend for every request
- Token kept out of browser JavaScript
- Changes recorded in the audit log
- Next.js and React updated in December 2026 to fix known security problems

## 9. What we chose, and what we did not

| We used | Not used | Reason |
|---|---|---|
| Next.js | Plain React website | Server pages keep the token safe |
| TypeScript | JavaScript | Finds mistakes before running |
| Tailwind CSS | A large ready-made admin template | Lighter, and matches our design |
| Server Actions | Calling the API from the browser | Token never reaches browser code |
| Web panel | Admin screens inside the app | Checking maps and evidence is easier on a large screen |

## 10. Current limits

- Place details cannot be edited with photos from the panel yet.
- Merging duplicate suggestions works in the backend but has no button in the panel yet.
- Hazards are entered as points; drawing an area on the map is planned.

## 11. What is new in this part

- It is a **checking system for AI suggestions**, not only a data table.
- Safety level, season and access are recorded for each place it approves.
- Hazard alerts directly change the trip plans that users get.
