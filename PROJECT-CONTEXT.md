# PROJECT-CONTEXT.md — Full background & decisions (read once, then use AGENTS.md)

This file is the full history of how this project was shaped. It covers what the student asked for, what research found, what was decided, what is built, and what comes next. Any developer or AI agent (Claude Code, Cursor, etc.) can continue from here without the original chat.

---

## 1. Who & why

- **Owner:** Hassaan Khalid — BSSE final year (7th semester), **University of Sargodha**, Pakistan. Flutter / FastAPI / Next.js developer (~2.5 yrs, 40+ apps).
- **Goal:** Final Year Project (FYP) + **research paper** (needed for applying abroad later) + a **real SaaS product** that can earn after university.
- **How Hassaan likes to work:**
  - Reply in casual **Hinglish / Roman Urdu**.
  - Be direct and action-ready, with no long lectures.
  - Give an honest **reality check**, not answers that only favour him.
  - Code must be **world-class, professional and fully modular**. Every constant/config lives in one place, so changing it once changes it everywhere.
  - The app and backend must be **fast**. The backend is custom (not BaaS).

## 2. University requirements (non-negotiable)

1. It must be a **proper product** that can be launched and used for real, not just a demo.
2. It must contain a **research gap**, so a research paper can come out of it.
3. It must **not** be "simple API glue" (call an API → show it) or a simple FastAPI wrapper.
4. It must include a **properly built machine-learning model** (self-trained).
5. It must be **unique**: something not already built.

The supervisor has already heard the basic idea and said: "acha hai, research karo ke isko aur behtar kaise bana sakte hain". A detailed presentation (technical + market) is due.

## 3. The original idea (as Hassaan described it)

An AI travel app for **Pakistan**:
1. The user enters **start point**, **destination** and **number of days**, then taps **"Start my journey"**.
2. The app shows **routes** (like Google Maps) plus the **main spots, organised day by day**.
3. Its key value is **hidden spots**. Example from his own Malam Jabba trip: Malam Jabba itself felt ordinary, but a local took them through village lanes to **"Zero Point"**, which was **not on Google Maps**. These places are shared on Instagram, TikTok and Facebook. The idea is to fetch that content (via LLM) and turn it into spots.
4. **Shortest route**, **current weather**, **photos and reviews** of spots (like Google Maps).
5. Results shown as a **map + cards** (not bullet points), with names and details.
6. A **"Re-route" button**: regenerate, mixing some previous places with new ones, with realistic day-wise timing (travel + stay).
7. Later: **hotels**, where paying hotels are shown on top with reviews (SaaS monetisation).
8. **Group trips:** e.g. 5 friends in one group with chat, a shared route, where they stayed and for how long, and tomorrow's plan.
9. **Parental control:** parents can see where the child is during a trip, without calling again and again.
10. **Auto photo albums:** photos taken at a place (Murree, Malam Jabba…) are grouped automatically into a folder per location. They stay **only on the phone**, not on the server.
11. Profile screen, trip history, etc. A mobile app + **web admin panel**. AI/ML generates the routes.
12. Hassaan saw a **Government of Punjab app for Murree** while visiting and wanted it researched.

## 4. Reality-check research (30 Oct 2026) — key findings

Full details: `Research/01-Competitor-Analysis.md`, `Research/03-Research-Gaps.md`.

**Verdict:** the idea is **not weak, but as originally proposed it is NOT unique**. "First AI travel planner for Pakistan" is **false**.

### Already exists in Pakistan
- **Travel.pk** free AI trip planner: day-by-day, PKR budget.
- **Wonderplan** (Pakistan itineraries).
- **Google Gemini in Search/Maps** builds itineraries, and its screenshot feature even picks "hidden spots from reels".
- Govt apps: **KP Tourism** (2019), **Visit GB**, **Magnificent Punjab** (PITB, Sep 2025; 3.6★, crash complaints), Punjab Tourism, **TDCP**.
- **The Murree app = "Safe Tourism Murree"**, Murree Police, launched 1 Mar 2026. It is a **safety/directory app**: AI chatbot, police/1122/traffic/PMD in one place, directory, live weather/traffic, women police station, "Text to DPO". It has **no itinerary, no hidden spots**, covers Murree only and is Android only. Its features are police claims and could not be independently verified.
- Marketplaces/OTAs: FindMyAdventure → GoZayaan, Bookme, Sastaticket, Pakrism.
- ⚠️ The **same idea already appears in other students' FYP proposals** online ("TravelTailor", "SafarSmart PK"), so differentiation is essential.

### Already exists globally
Wanderlog (group planning, route optimise, offline), Layla, Mindtrip, Stippl, **Polarsteps** (auto GPS + photos by place + family share, i.e. the album idea), **Life360** (the parental tracking idea), Atlas Obscura (hidden gems, thin Pakistan coverage), Komoot, TripIt, Hopper.

### Feature novelty score: only ~1.5 of 10 features are novel
| Feature | Status |
|---|---|
| Start/destination/days, day-wise spots, route/weather/photos/reviews, map + cards | commodity |
| **Hidden spots from Urdu/Roman-Urdu social posts + verification + geolocating unnamed places** | **novel → CORE** |
| **Re-route with realistic mountain-road timing** | **semi-novel → CORE** |
| Hotels/sponsored, group chat, parental tracking, photo albums | commodity → **Phase 2** |
| Profile/history/admin | boilerplate |

### Risks found
- **Instagram Graph API:** 30 hashtags per 7 days, only the last 24 h of media. **TikTok Research API:** University of Sargodha is **not eligible**. Logged-in scraping breaks ToS. *Meta v. Bright Data* (2024) is a US ruling about logged-out data only.
- **LLM hallucination:** GPT-4 passes only **0.6 %** of TravelPlanner constraints. LLM + solver reaches 93.9 % (MIT, NAACL 2025). So the **LLM never plans and never gives coordinates**.
- **Safety:** the Murree Jan 2022 tragedy (22–23 died) and weather warnings not shared. Unverified remote spots are a liability.
- **Google Maps cost:** the USD 200 monthly credit ended in March 2025, so we use **OSM + self-hosted OSRM**.
- **Connectivity:** weak signal in the north, so **offline is mandatory**.
- **Parental tracking:** PECA 2016 §16 consent; the PDP Bill is not enacted. Make it opt-in, time-bound and revocable ("Share trip with family").
- **Scope creep:** chat, tracking, booking and albums are each a whole app.

## 5. Decisions taken (final)

| Topic | Decision |
|---|---|
| Product name | **Unmapped** — "Discover the Pakistan maps don't show." Change it in `apps/mobile/lib/core/constants/app_constants.dart` and `apps/admin/src/config/site.ts` |
| Core / research focus | **Verified hidden-spot discovery** from code-mixed Urdu/Roman-Urdu/English social text + **mountain-aware multi-day itinerary optimizer** with stability-preserving re-route |
| MVP regions | **Swat / Malam Jabba** and **Murree / Galiyat** |
| Phase 2 (frozen; not in FYP) | family live-share (consent-based), group trips + chat, guide/jeep marketplace, sponsored hotels, on-device photo albums, Urdu UI, more regions |
| LLM role | weak labelling, intent parsing, descriptions only. **Never coordinates, never the final plan** (ADR-0004) |
| Safety | only `verified` places go into itineraries; danger alerts within 300 m exclude a spot; season gating; safety tier A/B/C |
| Data sources | public **logged-out** posts (manual), YouTube Data API, blogs, in-app submissions. Hashed authors, ≤280-char snippets, no images (`Research/07`) |
| Stack | Flutter (Riverpod, go_router, Hive, flutter_map) · FastAPI modular monolith · PostgreSQL 16 + PostGIS · Redis · OSRM · Next.js 15 admin · PyTorch/Transformers + LightGBM |
| ML models | **M1** XLM-R NER (PLACE/ANCHOR/ROUTE_HINT) · **M2** hidden/known classifier · **M3** credibility (monotone LightGBM) · **M4** travel-time residual vs OSRM · **M5** visit duration |
| Paper 1 | "Discovering and Verifying Hidden Tourist Spots from Code-Mixed Urdu/Roman-Urdu Social Media in Data-Scarce Mountain Regions" (dataset + models + geolocation + credibility) |
| Monetisation | guide/jeep/hotel commission, clearly-labelled sponsored listings, B2B for tour operators, data for tourism departments |

## 6. What is built (as of 2026-11-09)

| Part | Status | Verified? |
|---|---|---|
| Documentation (17 docs + 6 ADRs) | ✅ | — |
| Research (9 files + BibTeX) | ✅ | — |
| App Design (tokens, design system, brand, flows, screen specs) | ✅ specs. **No visual mockups yet** | — |
| Backend `services/api` (auth, users, regions, places, check-ins, reviews, submissions, trips, re-route, versions, offline bundle, hazards, weather, admin, audit) | ✅ | **20 pytest pass** incl. full PostGIS end-to-end; ruff + mypy (planner) clean; `alembic check` clean |
| Planner `app/planner` (TOPTW: insertion + 2-opt + swap, time windows, winter daylight, locks, stability re-route, single-day re-route, PKR budget) | ✅ | 150 spots × 5 days ≈ 0.05 s |
| Seed data (2 regions, 27 places, 5 demo hidden) | ✅ | coordinates approximate; hidden ones are demo placeholders |
| Admin `apps/admin` (login with role check, dashboard, verification queue, places, hazards, users, audit) | ✅ | typecheck + production build pass; Playwright screenshot OK |
| Mobile `apps/mobile` (52 Dart files: auth, onboarding, explore, plan trip, itinerary map + day chips + stop cards + re-route sheet, place detail + check-in, my trips, profile, offline cache + sync queue + tile store) | ✅ code written | ❌ **NEVER COMPILED** (no Flutter in build environment). First job: `flutter analyze` |
| ML `ml/` (normalisation, rule extractor, gazetteer, route hints, resolver, clustering, credibility, discovery pipeline, NER/M4 training scripts, Label Studio config) | ✅ | **9 pytest pass**. No real model trained yet (no data yet) |
| Pipelines (OSM gazetteer, YouTube, manual CSV, hazard advisories) + `scripts/import_candidates.py` | ✅ | 1 test |
| Infra (docker-compose, OSRM prep, Caddy, backup, CI, Makefile, `scripts/setup-windows.ps1`) | ✅ | `docker compose config` OK |

## 7. How to run (Windows)

```powershell
cd "D:\Work\My Work\Final Year Product\Code Base"
.\scripts\setup-windows.ps1      # Docker Desktop must be running
# then:
cd services\api; .venv\Scripts\uvicorn app.main:app --reload    # http://localhost:8000/docs
cd apps\admin; npm run dev                                       # http://localhost:3000  (admin@unmapped.pk / ChangeMe123)
cd apps\mobile; flutter run --dart-define=API_BASE_URL=http://10.0.2.2:8000/api/v1
```
Details: `Documentation/14-DevOps-Deployment.md`, `Code Base/apps/mobile/README.md`.

## 8. NEXT STEPS (in order) — start here

1. **First compile of the Flutter app.** Run `flutter create . --org pk.unmapped --project-name unmapped --platforms=android,ios`, then `flutter pub get`, `flutter analyze` and `flutter test`, and fix every analyzer error. Then add the location permissions (`apps/mobile/README.md`).
2. Run the backend + admin locally with `setup-windows.ps1` and confirm the 20 tests pass on Windows.
3. Run the app against the local API end-to-end: register → plan Swat 3 days → re-route → download offline.
4. **Visual mockups** of key screens (Explore, Plan trip, Itinerary, Place detail, Re-route sheet) from `App Design/04-Screen-Specs.md` and `design-tokens.json`.
5. **Supervisor presentation**: use `Research/08-Supervisor-Presentation-Notes.md`. A slide deck can be made from it.
6. Get the ethics doc (`Research/07`) signed off, then start data collection (manual sheet + `pipelines/youtube_collect.py` + `pipelines/osm_gazetteer.py`).
7. Set up Label Studio and run the pilot annotation round (50 posts × 2 annotators, guidelines in `Research/05`).
8. Product backlog (`Documentation/12`): road-geometry polylines, place photos, search screen, spot submission screen, review screen, map-drawn hazards in admin.

## 9. Open questions (ask Hassaan)
- Team members' names/roles and the supervisor's name (README team table is TBD).
- Git: initialise a repo and push to GitHub? (CI is ready in `Code Base/.github/workflows/ci.yml`.)
- Delete `unmapped-fyp-backup.zip` in the root (it is just a backup of this initial delivery).

## 10. Where things are
| Need | File |
|---|---|
| Rules + where to change what | `AGENTS.md` |
| Live task board | `PROJECT-STATUS.md` |
| Scope / requirements | `Documentation/01-PRD.md`, `02-SRS.md` |
| Architecture / DB / API | `Documentation/03`, `04`, `05` |
| ML / optimizer | `Documentation/06`, `07` |
| Competitors / gaps / paper | `Research/01`, `03`, `04` |
| UI | `App Design/` |
