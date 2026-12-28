# Hassaan Khalid: Mobile App and Backend

**Project:** Unmapped, a travel app that finds and verifies places missing from maps (Swat and Murree/Galiyat)
**Role:** Flutter app, FastAPI backend, trip planner and deployment
**Status (28 Dec 2026):** the app runs against the live backend; the backend is deployed on our server

## 1. Summary

| Item | Value |
|---|---|
| Mobile app | Flutter (Dart), Android and iOS from one codebase |
| App size | 128 Dart files, about 19,600 lines |
| Backend | Python, FastAPI, 91 API endpoints |
| Database | PostgreSQL 16 with PostGIS, 26 tables |
| Automated tests | 50 app tests, 152 backend tests |
| Hosting | Docker containers on a VPS, HTTPS, automatic deployment from GitHub |

## 2. App architecture

The app is **feature-first and layered**. Each feature has its own folder, and each layer has one job.

```
Screens and widgets  ->  Riverpod providers  ->  Repositories  ->  API (Dio)
                                                               ->  Local cache (Hive)
                                                               ->  Secure storage (login tokens)
```

| Layer | Job | Rule |
|---|---|---|
| Presentation | Screens, widgets | Makes no network calls |
| State | Riverpod providers | Holds data, loading and error states |
| Data | Repositories, models | Only layer that talks to the API or cache |
| Core | Theme, router, network, storage | Shared by all features, depends on none |

**Feature modules:** auth, onboarding, home, places, trips, offline, guides, bookings, emergency, account, profile.

## 3. Packages used in the app

| Need | Package |
|---|---|
| State management | flutter_riverpod |
| Navigation | go_router |
| Networking | dio |
| Offline storage | hive_ce |
| Secure token storage | flutter_secure_storage |
| Maps | flutter_map (OpenStreetMap tiles) |
| GPS | geolocator |
| Google login | google_sign_in |
| Notifications | flutter_local_notifications |
| Images, sharing | cached_network_image, share_plus |

## 4. App features

**Account**
- Register, login, Google sign-in, forgot password
- Profile, travel preferences, notifications, settings, English and Urdu interface

**Discover**
- Home, explore, search and nearby places
- Place page with photos, reviews, safety level and location
- Save places, write reviews, check in at a place, submit a new spot

**Plan a trip**
- Choose the start, destination, days, vehicle, pace and interests
- Day-by-day plan on a map with cards
- **Re-route:** changes part of the plan and keeps the stops you like
- Plan history, with the option to restore an older version
- Budget estimate in PKR

**During the trip**
- Weather, hazard alerts, readiness check with packing list
- Prayer times, emergency numbers
- Shared expenses with "who owes whom"
- Group trip with an invite code, shared photo album
- Family live location: optional, time-limited, can be stopped at any time

**Offline**
- A downloaded trip opens without internet
- Check-ins and reviews made offline are sent later, without duplicates

**Marketplace:** local guides, experiences and booking requests

## 5. How a trip is made

1. The app sends the start, destination, days and preferences to the backend.
2. The backend loads only **verified** places and removes those that are out of season or near a danger alert.
3. OSRM gives road times, or a distance-based estimate if it is not available. The travel-time model then adjusts them for mountain roads.
4. The visit-duration model estimates the time needed at each place.
5. The optimizer builds the day-by-day plan.
6. The app shows it and saves it for offline use.

## 6. The trip optimizer

The task is a known research problem, the **Team Orienteering Problem with Time Windows**: choose the best places and their order within limited time.

- **Score of a place:** interest match, credibility, popularity and a bonus for hidden spots, minus a penalty for difficult access
- **Method:** greedy insertion, then local search (2-opt and swap)
- **Limits:** opening hours, daily hours, maximum stops per day, short winter daylight, locked places

## 7. Backend

**Architecture:** modular monolith. It is one application with separate modules: auth, users, regions, places, trips, expenses, social, bookings, hazards, weather, verification and admin.

| Part | Technology |
|---|---|
| API | FastAPI, Pydantic |
| Database access | SQLAlchemy (async), Alembic migrations |
| Location search | PostGIS |
| Cache | Redis |
| Road times | OSRM |
| Weather | Open-Meteo |
| Deployment | Docker Compose, Caddy (HTTPS), GitHub Actions |

**Security**
- Passwords hashed with Argon2
- Access token valid for 15 minutes, with a refresh token that changes on each use
- Limits on repeated login and trip requests
- Role checks for traveller, moderator and admin

## 8. What we chose, and what we did not

| We used | Not used | Reason |
|---|---|---|
| Flutter | Separate Android and iOS apps | One codebase, less work to maintain |
| Riverpod | setState everywhere, GetX | Easy to test, keeps logic out of screens |
| Hive | Online-only app | Signal is weak in the mountains |
| Own FastAPI backend | Firebase | We need map queries, our optimizer and our ML models |
| Modular monolith | Microservices | Simpler for a team of three; modules can be split later |
| PostgreSQL + PostGIS | MongoDB | Strong support for location data and related tables |
| OpenStreetMap + OSRM | Paid Google Maps routing as the base | Lower cost, and we can control the data |
| Optimizer | ChatGPT writing the plan | A language model can break time limits and invent places |

## 9. Current limits

- Some guides, experiences and places are demo entries for now.
- The app covers two regions.
- Booking is a request system. Online payment is not connected.
- Crash reporting and map marker grouping are planned.

## 10. What is new in this part

- The planner uses **only verified places**, including hidden spots that maps do not show.
- Travel times are adjusted for mountain roads, season and vehicle.
- Re-route changes the plan without throwing away all of it.
- A whole trip works offline.
