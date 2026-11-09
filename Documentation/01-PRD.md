# Product Requirements Document (PRD) — Unmapped

| Field | Value |
|---|---|
| Product | Unmapped — AI Travel Planner for Pakistan |
| Version | 1.0 (FYP baseline) |
| Status | Draft for supervisor review |
| Owner | Hassaan Khalid |
| Last updated | 2026-11-09 |

---

## 1. Problem

Domestic tourism in Pakistan's northern areas is growing fast, but planning a trip is still guesswork:

1. **Hidden places are invisible.** The best spots (e.g. *Zero Point* above Malam Jabba) are known to locals and appear in Instagram, TikTok and Facebook posts, usually in Urdu or Roman Urdu. They are **not on Google Maps**, so travellers find them only by luck or through a local guide.
2. **Generic plans are unrealistic.** AI planners (ChatGPT, Gemini, Travel.pk, Wonderplan) produce itineraries that ignore mountain-road travel times, opening hours, daylight and seasonal access. GPT-4-class models pass only **0.6 %** of TravelPlanner's constraint checks.
3. **Safety information is fragmented.** Road closures, landslides and snow warnings sit in separate NDMA, PMD, NHMP and NHA channels. The 2022 Murree tragedy showed the cost of warnings not reaching tourists.
4. **Connectivity drops.** Mobile signal is weak exactly where tourists need guidance.

## 2. Vision

> Every traveller in Pakistan gets a plan as good as a trusted local's: realistic, safe and full of places they would never have found alone.

## 3. Goals & non-goals

### Goals (FYP scope)
| ID | Goal | Measure |
|---|---|---|
| G1 | Discover hidden spots automatically from social text | NER F1 ≥ 0.75, hidden-spot classifier macro-F1 ≥ 0.75 |
| G2 | Only show credible, safe spots | ≥ 90 % of shown hidden spots confirmed by field/guide check |
| G3 | Produce feasible itineraries | ≥ 95 % of generated days finish within the daily time budget |
| G4 | Work offline | Saved trip opens with airplane mode on |
| G5 | Be fast | Itinerary generated in < 3 s (p95) for a 5-day trip |
| G6 | Publishable research | 1 paper submitted (dataset + model) |

### Non-goals (for FYP)
- Real-time group chat, payments, hotel booking engine, AR, international destinations.
- Turn-by-turn voice navigation. The app hands off to Google Maps or OSM navigation.

## 4. Target users & personas

| Persona | Description | Key need |
|---|---|---|
| **Ali, 22, student group leader** | Plans 3–5 day trips with 4–6 friends on a budget | Cheap, exciting, "Insta-worthy" hidden spots; PKR budget |
| **Sana, 30, family traveller** | Travels with kids and parents | Safety, road status, realistic timing, washrooms/food stops |
| **Bilal, 35, tour operator** | Runs group tours from Lahore/Islamabad | Fast itinerary builder for clients (B2B) |
| **Local guide, Swat** | Knows hidden places | Get bookings, add/verify spots |
| **Admin/moderator** | Unmapped team | Verify spots, publish hazard alerts |

## 5. User stories (MVP)

| ID | As a … | I want to … | So that … | Priority |
|---|---|---|---|---|
| US-01 | traveller | sign up with email/Google | my trips are saved | Must |
| US-02 | traveller | enter start, destination, days, start date, travel style and budget | I get a plan that fits me | Must |
| US-03 | traveller | see a day-by-day itinerary on a map and as cards | I understand each day at a glance | Must |
| US-04 | traveller | see hidden spots marked with a badge and a credibility score | I can trust them | Must |
| US-05 | traveller | tap a place to see photos, description, best time, access difficulty, reviews | I can decide | Must |
| US-06 | traveller | press **Re-route** (for the whole trip or one day) | I get alternatives while keeping places I liked | Must |
| US-07 | traveller | lock or remove a place before re-routing | the plan respects my choices | Should |
| US-08 | traveller | see weather per day and active hazard alerts on my route | I stay safe | Must |
| US-09 | traveller | download a trip for offline use | it works with no signal | Must |
| US-10 | traveller | mark "I visited" with an optional photo | I help verify spots | Must |
| US-11 | traveller | submit a new hidden spot | others can discover it | Should |
| US-12 | traveller | see an estimated PKR budget | I can plan money | Should |
| US-13 | traveller | see trip history | I can revisit plans | Should |
| US-14 | traveller | open navigation to the next stop | I get there | Must |
| US-15 | admin | review, merge, verify or reject spot candidates | only good spots go live | Must |
| US-16 | admin | create or expire hazard alerts on a map | travellers are warned | Must |
| US-17 | admin | see dashboards (users, trips, spots, verification rate) | I track health | Should |
| US-18 | traveller | share a live trip with family (opt-in, time-bound) | they don't need to keep calling | Phase 2 |
| US-19 | group | plan together and see the same itinerary | we coordinate | Phase 2 |
| US-20 | traveller | see my trip photos auto-grouped by place (on-device only) | I relive the trip | Phase 2 |
| US-21 | traveller | book a verified local guide or jeep | I reach hard spots | Phase 2 |
| US-22 | hotel | pay for a clearly labelled sponsored listing | I get customers | Phase 2 |

## 6. Feature scope

### MVP (FYP-I + FYP-II)
1. **Auth & profile**: email/password and Google sign-in, travel preferences.
2. **Trip planner input**: start, destination/region, days, start date, pace (relaxed/normal/packed), interests, budget, vehicle type.
3. **Itinerary engine**: OPTW multi-day optimizer that uses verified spots, learned travel times and visit durations, opening hours and daylight.
4. **Itinerary view**: map with day-coloured polylines, horizontal day tabs, place cards, timeline.
5. **Re-route**: whole trip or a single day, with lock/remove and a plan-stability constraint.
6. **Place details**: photos, description, hidden badge, credibility, access difficulty, season, reviews, "I visited".
7. **Hazards & weather**: active alerts on the map and weather per day.
8. **Offline**: trip, place data and map tiles for the trip bounding box.
9. **Crowd verification & spot submission.**
10. **Trip history.**
11. **Admin panel**: verification queue, spots CRUD, hazards, users, analytics.
12. **ML pipeline**: M1 NER, M2 hidden classifier, M3 credibility, M4 travel-time correction, M5 visit duration (pilot).

### Phase 2 (post-FYP)
Family live-share, group trips, guide/jeep marketplace, sponsored listings, on-device photo albums, more regions, Urdu UI.

## 7. Success metrics (product)

| Metric | Target at pilot (100 users) |
|---|---|
| Trip-plan completion (input → itinerary) | ≥ 80 % |
| Re-route usage | ≥ 30 % of trips |
| Offline download rate | ≥ 40 % |
| "I visited" check-ins per completed trip | ≥ 2 |
| SUS usability score | ≥ 75 |
| Crash-free sessions | ≥ 99.5 % |

## 8. Monetisation (post-FYP)

1. Commission on guide, jeep and hotel bookings (10–15 %).
2. Sponsored listings, always labelled "Sponsored" and never placed inside the optimizer ranking.
3. B2B itinerary builder for tour operators (monthly SaaS).
4. Tourism analytics and verified-spot data for provincial departments.

## 9. Constraints & assumptions

- Team of 3–4 students, ~2 semesters, near-zero budget. This means free tiers, OSM and self-hosted OSRM.
- Google Places is used only for photos and reviews of *known* places, within the free monthly quota.
- No logged-in scraping. Data comes from public logged-out posts, YouTube transcripts, manual curation and in-app submissions (`Research/07-Ethics-Data-Collection.md`).
- Pakistan has no enacted comprehensive data-protection law. We follow PECA 2016 §16 consent principles and the draft PDP Bill as a best practice.

## 10. Risks (summary — full list in `15-Risk-Register.md`)

| Risk | Mitigation |
|---|---|
| Too little labelled data | Weak labelling with an LLM, then human correction; active learning |
| Wrong coordinates for hidden spots | Never auto-publish; admin + crowd verification |
| Scope creep | Phase-2 list is frozen; changes need supervisor sign-off |
| Map API cost | OSM + OSRM; Google only for photos |
| Safety incident | Verified-only spots, hazard override, disclaimers, season gating |

## 11. Release plan

See `12-Roadmap-and-Sprints.md`. FYP-I ends with the proposal, docs, dataset v0, API + planner and app skeleton. FYP-II ends with the full MVP, trained models, pilot and paper submission.
