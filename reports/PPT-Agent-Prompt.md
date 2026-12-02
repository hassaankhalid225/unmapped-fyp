# Prompt: Unmapped FYP approval presentation (.pptx)

Copy everything below the line and give it to the AI agent.

---

## Your task

Build a PowerPoint file (`.pptx`) of **42–50 slides**. A three-person student team will use it
to present their Final Year Project to their supervisor and **get the project approved**.
The supervisor must leave convinced of four things:
1. The project solves a real problem.
2. It is **not** "just an API wrapper" or "just ChatGPT".
3. It contains **self-trained machine-learning models** and a **research gap** that can become a paper.
4. The team can deliver it, because a large part is already built and running.

Use only the facts in this prompt. **Do not invent** numbers, users, accuracy results, quotes or
partnerships. If a slide needs a number this prompt does not give, write a placeholder such as
`[TBD]`. No ML model has been trained on real data yet, so **never show model accuracy as
achieved**. Show it as a *target* or a *planned experiment*.

Language: English, short and confident, at the level of a university panel. Speaker notes may
use simple English.

---

## 1. Design direction ("next-level" UI)

The deck must look like it belongs to the app. It should feel like a premium travel-tech product
and not like a default template.

**Brand**
- **Product name:** Unmapped
- **Tagline:** "Discover the Pakistan maps don't show."

**Colour palette** (use exactly these):
| Role | Hex |
|---|---|
| Primary, forest green | `#1B4332` |
| Dark green | `#133527` |
| Mid green | `#2D6A4F` |
| Soft green | `#52B788` |
| Mist background | `#EAF2ED` |
| Accent, marigold (highlights, key numbers, "hidden spot" markers) | `#F59E0B` |
| Ink text | `#111827` |
| Muted text | `#6B7280` |
| Light background | `#F8F9FA` |
| White | `#FFFFFF` |

**Typography:** use a clean geometric sans for both headings and body (for example Poppins,
Inter or Plus Jakarta Sans). Headings should be bold and large, body text 14–18 pt. Use no more
than about 6 lines of body text per slide. Put the detail in the speaker notes instead.

**Visual language:**
- Mountain silhouettes or contour-line patterns as subtle backgrounds.
- Dark forest-green section dividers with large white titles.
- Rounded cards (about 16 px radius) with soft shadows.
- Marigold pin icons for "hidden spots".
- Icons from one consistent line-icon set.

**Layouts:** mix these, and never use plain bullet slides back to back:
- Full-bleed hero
- 2–3 column cards
- Big-number stat slides
- Timelines
- Flow diagrams with arrows
- Comparison tables with ✓ / ✗
- Phone-mockup frames

**Screenshot placeholders:** wherever an app or admin screenshot belongs, insert a **phone frame**
(about 9:19.5) or a **browser/laptop frame** (16:10).
- Inside it, put a light-grey placeholder that reads `SCREENSHOT: <screen name>`.
- Make each one a separate, easily replaceable picture shape.
- The team will paste the real screenshots in later.
- Put 1–3 phone frames on a slide, each with a short caption and 2–3 callouts pointing at features.

**Diagrams:** draw the architecture and the ML pipeline as real shapes and arrows (editable), not
as images.

**Slide furniture:**
- Slide numbers.
- A small footer reading "Unmapped · FYP 2026–27".
- A consistent title position on every slide.
- 16:9 aspect ratio.

---

## 2. Project facts (the source of truth)

### Team and university
- **University:** University of Sargodha, BS Software Engineering (BSSE), Final Year Project
  2026–27.
- **Supervisor:** `Sir Summair raza` (placeholder).

| Member | Role | Owns |
|---|---|---|
| **Hassaan Khalid** | Mobile & Backend Lead | The whole Flutter mobile app, the FastAPI backend, the database, the trip optimizer, deployment (VPS, CI/CD) |
| **Ehtisham Haider** | Admin Panel Lead | The Next.js admin panel: dashboard and analytics, the hidden-spot verification queue, places, hazard alerts, user and role management, audit log |
| **Ali Akbar** | AI / ML Lead | Data collection and annotation, training and evaluating models M1–M5 on Kaggle GPUs, ONNX export, the hidden-spot discovery pipeline, the research paper experiments |

### The problem
- Pakistan's best northern spots are often **not on Google Maps at all**.
- **Origin story:** on a trip to Malam Jabba (Swat), Malam Jabba itself felt ordinary. A local
  then led the team through village lanes to **"Zero Point"**, a stunning viewpoint that Google
  Maps does not show.
- This kind of knowledge lives in **Urdu, Roman-Urdu and mixed-language** Instagram, TikTok,
  Facebook and YouTube posts, and with locals. Tourists cannot search it.
- Generic planners give unrealistic plans for **mountain roads**: real travel time on hill roads
  and jeep tracks is far above the Google or OSRM estimate.
- **Safety:** in the January 2022 Murree tragedy, 22–23 people died in their cars in a snowstorm,
  and the inquiry found weather warnings were not shared publicly. Hazard information is spread
  across NDMA, PMD, NHMP and NHA, with no public API.
- **Connectivity:** mobile signal is weak in the north, so a travel app there must work
  **offline**.

### The solution: Unmapped
A mobile app plus web admin panel that:
1. **Discovers verified hidden spots.** Self-trained models read code-mixed social posts, find
   place mentions (including unnamed ones like "upar wala view point"), geolocate them and score
   their credibility. A human moderator verifies them. **Only verified spots are ever shown to
   travellers.**
2. **Plans realistic multi-day trips.** The user picks a start, a destination and the number of
   days, and taps "Start my journey". A **mountain-aware optimizer** builds a day-by-day plan on a
   map with cards. It uses learned travel times and visit durations, and respects daylight,
   opening hours, season and hazards.
3. **Re-routes** with one tap. It keeps the places the user liked, swaps in new ones, and keeps
   the timing realistic. Previous versions can be restored.
4. **Keeps travellers safe.** It shows verified places only, safety tiers A/B/C, season gating
   (snow-bound or monsoon months), live hazard alerts (a blocked spot within 300 m is removed from
   plans), weather, an emergency screen, and full **offline** trips.

**MVP regions:** Swat / Malam Jabba, and Murree / Galiyat.

### Honest market reality check (show this; it builds trust)
"First AI travel planner for Pakistan" is **false**, and the team says so openly.

| Product | What it has | What it lacks |
|---|---|---|
| Travel.pk planner, Wonderplan, Google Gemini in Maps/Search | AI day-by-day itineraries | No hidden spots, no local-language data, no mountain realism, cannot show places that are not on Google |
| Government apps: KP Tourism (2019), Visit GB, Magnificent Punjab (PITB 2025; 3.6★, crash complaints), Punjab Tourism, TDCP | Directories and booking | No planning |
| Safe Tourism Murree (Murree Police, March 2026) | Safety directory, chatbot, police/1122 contacts | No itinerary, no hidden spots, Murree only, Android only |
| Global: Wanderlog, Layla, Mindtrip, Stippl, Polarsteps, Life360, Atlas Obscura, Komoot | Itineraries, group planning, tracking, curated "hidden gems" | Thin Pakistan coverage, English-first |
| Other students' FYP ideas (TravelTailor, SafarSmart PK) | "AI itinerary for Pakistan" | The same commodity idea, so differentiation is essential |

**Feature novelty:** only about 1.5 of 10 planned features are novel, so the project is built
around them:
- **Core (novel):** hidden-spot discovery from Urdu/Roman-Urdu social text, with verification and
  geolocation of unnamed places.
- **Core (semi-novel):** re-routing with realistic mountain travel timing.
- **Commodity, done well:** map, cards, weather, reviews, profile.
- **Frozen for Phase 2:** group chat, family live-share, hotel ads, photo albums.

### Novelty and research gaps
| # | Gap | Evidence | Our contribution |
|---|---|---|---|
| G1 | No itinerary dataset for **mountainous, data-sparse, developing-country** tourism | Benchmarks such as TravelPlanner, ITINERA, TripCraft and UTP-Bench are all urban and data-rich | A Swat + Galiyat dataset of places, travel times and visit durations |
| G2 | No hidden-place discovery from **code-mixed Urdu / Roman-Urdu** text | POI discovery work is English/Chinese and geotag-based; Urdu NER datasets are not about tourism | An annotated corpus, plus NER (M1) and a hidden/known classifier (M2) |
| G3 | **Unnamed or informal places** cannot be geolocated with gazetteers | Gazetteers only cover named, mapped places | A resolver that combines anchor + route hint + geotag and gives an uncertainty radius |
| G4 | OSRM and Google ETAs are **biased on mountain roads** | Hill roads, jeep tracks and seasonal closures | A learned travel-time correction (M4) |
| G5 | **Credibility and safety** of places taken from social media are unstudied | Promotional posts, hallucination, outdated information | A calibrated credibility model (M3) and safety tier (M3b), with a human in the loop |

**Key literature to cite:**
- **TravelPlanner** (Xie et al., ICML 2024): GPT-4 agents pass only **0.6 %** of the planning
  constraints.
- **LLM + formal solver** (Hao et al., NAACL 2025): the pass rate rises to **93.9 %**.
- **ITINERA** (EMNLP 2024): pure-LLM routes are circuitous.
- **TripCraft** (ACL 2025).
- Vansteenwegen et al. (2009): iterated local search for the Team Orienteering Problem with Time
  Windows.
- XLM-R (Conneau et al., 2020); MuRIL (Khanuja et al., 2021); HDBSCAN.

**Planned paper (Paper 1):** "Discovering and Verifying Hidden Tourist Spots from Code-Mixed
Urdu/Roman-Urdu Social Media in Data-Scarce Mountain Regions".
- **Target venues:** WNUT and low-resource NLP workshops at ACL venues, SIGSPATIAL LocalRec /
  UrbComp, PeerJ CS, IEEE Access, ISPRS IJGI. A local IEEE or NUST conference is a good first
  venue.
- **Second paper (later):** mountain travel-time and visit-duration learning, plus
  stability-preserving re-planning.

### "This is not an API wrapper and not ChatGPT" (give this its own slide)
- **The LLM never plans a trip and never produces coordinates.** It is used only for weak
  pre-labelling and language help.
- Plans come from **our own optimizer**, a multi-day TOPTW solver. It uses insertion, then 2-opt,
  then swap local search, with time windows, winter daylight, locked spots and stable re-routing.
  It solves 150 candidate spots × 5 days in about **0.05 s**.
- Hidden spots come from **five self-trained ML models** on our **own annotated dataset**,
  trained on Kaggle GPUs, exported to ONNX and served by our own backend.
- Google Maps' free credit ended in March 2025, so the project uses **OpenStreetMap + a
  self-hosted OSRM** router. That is cheaper and fully under our control.

### Tech stack and architecture
- **Mobile:**
  - Flutter (iOS and Android), Riverpod, go_router.
  - Hive offline cache with a sync queue for check-ins and reviews made offline.
  - flutter_map with an offline tile store; Google sign-in.
- **Backend:**
  - FastAPI modular monolith: auth, users, regions, places, check-ins, reviews, submissions,
    trips, re-route, versions, offline bundle, hazards, weather, bookings, notifications, admin,
    audit.
  - PostgreSQL 16 + PostGIS, Redis, Alembic migrations, JWT with refresh-token rotation, rate
    limiting.
- **Admin:** Next.js 15 (server actions, token kept in an httpOnly cookie).
- **ML:** PyTorch + Hugging Face Transformers (XLM-RoBERTa), LightGBM, ONNX Runtime (int8),
  Label Studio, Kaggle notebooks.
- **Infrastructure:**
  - Docker Compose on a live VPS behind Caddy (HTTPS).
  - GitHub Actions: CI tests on every push, auto-deploy to the VPS, and an iOS build.
  - Weather from Open-Meteo.
- **Architecture diagram** to draw:
  `Flutter app ⇄ FastAPI (planner + ML adapters) ⇄ PostGIS / Redis / OSRM`.
  - Show the Next.js admin talking to the same API.
  - Show an offline ML pipeline: `posts → models → candidates → admin verification queue →
    verified places → planner`.

### Current progress (already built; show it as proof the team can deliver)
- **Backend:** live in production at `unmapped-api.92-5-11-155.sslip.io`, auto-deployed from
  GitHub. 75 automated API tests pass.
- **Admin panel:** live at `unmapped-admin.92-5-11-155.sslip.io`.
- **Mobile app:** runs on real phones against the live API, with offline-first caching. 31
  automated tests pass.
- **ML:** the full training stack for M1–M5 is built (data tooling, training, evaluation, ONNX
  export, model registry), with three Kaggle notebooks and a step-by-step guide. 30 ML tests
  pass.
- **Planner:** the optimizer and re-routing work end to end.
- **Docs:** 17 design documents (PRD, SRS, architecture, database, API, ML design, optimizer,
  security, testing, DevOps, risk register) plus research files.
- **Seed data:** 2 regions, 27 places. The hidden spots in the seed are demo placeholders until
  real data is collected.

---

## 3. Mobile app screens (one section; the team adds screenshots)

Make **one slide per group** below. Each slide has phone-frame placeholders, a one-line purpose
and 2–3 feature callouts.

1. **Splash and onboarding:** brand intro over a mountain scene, then onboarding about interests
   and travel style.
2. **Sign in:** login, register, forgot password, "Continue with Google".
3. **Home:** a hero mountain banner, hidden-spot cards, regions. A bottom navigation bar (Home ·
   Explore · **Plan a trip**, a raised, animated centre button · Trips · Profile).
4. **Explore and search:** the explore feed, the map of verified places (marigold pins for hidden
   spots), search, nearby places, valley/region pages.
5. **Place detail:** full-bleed photo, safety tier, best season, access difficulty, reviews,
   "I visited" check-in (verified within 500 m), save, directions.
6. **Plan a trip:** pick start, pick destination, then days, pace, interests and budget (PKR),
   then the "Building your trip" animation.
7. **Itinerary (the hero screen):** a map with the day route, day chips, stop cards with arrival
   and departure times, travel time per leg, a **re-route sheet** (keep / lock / exclude spots,
   restore an earlier version), the trip map and trip weather.
8. **My trips and offline:** trip list, **download a trip for offline use** that then opens in
   airplane mode, offline trips.
9. **Community data:** submit a hidden spot (feeds the verification queue), my spots, write a
   review, place reviews.
10. **Safety:** emergency screen (1122, police, NHMP), live hazard alerts, season warnings.
11. **Profile:** travel passport and tiers, saved places, visited places, album, my bookings,
    guides and experiences, notifications, preferences, settings, help, legal, about.
12. **Phase 2 preview** (clearly labelled "Phase 2, not in FYP scope"): group trip, and
    consent-based family share / live location.

## 4. Admin panel screens (one section; laptop-frame placeholders)

1. **Login** (role-checked: only moderators and admins).
2. **Dashboard:** KPI cards, 30-day analytics chart with region filter (All / Swat / Murree),
   revenue curve, bookings activity table with search, sort, CSV export and print.
3. **Verification queue (the most important admin screen):**
   - ML-found and user-submitted candidates, each with credibility score, source snippets and a
     map link.
   - **Approve** (edit the name, category, safety tier, access, season months) / **Reject** with
     a reason / **Merge** duplicates.
   - The approval checklist:
     1. At least 2 independent sources, or 1 field or guide confirmation.
     2. The pin is within 200 m on satellite imagery.
     3. A safety tier is set (tier C needs an access note).
     4. Season months are set.
     5. The place is not private or restricted land.
4. **Places:** search and browse all places with their status and credibility.
5. **Hazards:** publish point or road-corridor alerts with presets (landslide, snow, flood, road
   closed) and expiry. Hazard-blocked spots are dropped from trip plans.
6. **Users:** change roles (traveller / moderator / admin), suspend or reactivate.
7. **Audit log:** an immutable record of every admin action.

Add one slide with the **moderation workflow** as a state diagram:
`new → approved → verified place shown in itineraries`, `new → rejected`, `new → merged`.

## 5. AI / ML section (the most detailed part, about 10–12 slides)

### 5.1 Pipeline overview slide (diagram)
```
Public posts (Urdu / Roman-Urdu / English / mixed)
  → text normalisation (spelling variants, dedupe, promo detection)
  → M1 NER: find place mentions
  → M2 classifier: hidden / known / not-a-place, plus tourist-worthy
  → geocoder: anchor + route hint + geotag → coordinates with an uncertainty radius
  → clustering (HDBSCAN): merge mentions of the same place
  → M3 credibility score, plus M3b safety tier
  → admin verification queue (human in the loop)
  → verified place
  → trip optimizer, using M4 travel time and M5 visit duration
```

### 5.2 One slide per model
Each model slide has this layout: **What it does · Why we need it · Input → Output · Model /
technique · Training data · How we evaluate (target) · Where it runs in the product.**

**M1: Spot-mention NER**
- **Task:** find spans in noisy code-mixed text. There are three labels:
  - **PLACE:** the spot itself, for example "Zero Point".
  - **ANCHOR:** a known town or village it is near.
  - **ROUTE_HINT:** for example "Kalam se 20 min aage", "upar wala".
- **Model:** XLM-RoBERTa encoder with a BIO-constrained CRF layer.
- **Training:**
  - Layer-wise learning-rate decay, mixed precision, early stopping.
  - Each data source has its own weight: gold 1.0, synthetic 0.5, weak 0.3.
- **Evaluation:** strict span F1 (seqeval) overall, per script (Urdu / Roman-Urdu / English /
  mixed) and on unseen places, with 95 % bootstrap confidence intervals.
- **Compared against:** a rule baseline, mBERT, MuRIL, and GPT/Gemini zero-shot and few-shot.
- **Ablations:** without weak labels, without the CRF, 3 random seeds.
- **Serving:** ONNX int8 on CPU, with a rule-based fallback.

**M2: Hidden-spot classifier**
- **Task:** for each mention, decide **hidden / known / not-a-place**, and whether it is
  **tourist-worthy**.
- **Model:** XLM-R text representation combined with 9 tabular features in a multi-task network
  (two heads). The tabular features include whether OpenStreetMap / the gazetteer already knows
  the place, the distance to an anchor, mention counts and the number of independent authors.
- **Baseline:** TF-IDF + logistic regression.
- **Evaluation:** macro-F1, confusion matrix, per script, text-only vs text + tabular.

**M3: Credibility model (plus M3b: safety tier)**
- **Task:** estimate the probability that a candidate spot is real. The result ranks the
  moderators' queue.
- **Model:**
  - LightGBM with **monotone constraints**: more independent sources can never lower the score.
  - Isotonic calibration.
  - SHAP explanations, so moderators can see *why* a spot scored high.
- **Features:** independent authors, geotag agreement, promotional-language score, recency,
  check-ins, and others.
- **Evaluation:** AUC with 95 % CI, PR-AUC, calibration error (ECE), precision@10 / @20 of the
  queue.
- **M3b:** a LightGBM multiclass model that predicts safety tier A/B/C. It is evaluated with
  macro-F1 and quadratic weighted kappa, and it counts how often a dangerous C spot is called A
  (this must be ~0).

**M4: Mountain travel-time correction**
- **Problem:** OSRM assumes road speeds from map tags, but mountain roads (slope, surface, season,
  vehicle) are much slower.
- **Model:** LightGBM predicts the **ratio actual / OSRM** for each road leg, in log space,
  clipped between ×0.8 and ×4.0.
- **Data:** our own GPS traces from field trips (GPX → legs).
- **Target:** reduce MAPE by **≥ 30 % vs raw OSRM**.
- **Serving:** online in the backend. Every planned leg is corrected.

**M5: Visit-duration model**
- **Task:** how long people really stay at a spot, given its category, access difficulty,
  popularity, group size, pace and season.
- **Model:** LightGBM on log(minutes), clipped to 10–360 minutes.
- **Data:** in-app check-in dwell times and a post-trip survey.
- **Target:** MAE **≤ 15 min**, beating the category-median baseline.
- **Serving:** online in the planner, so day schedules are realistic.

### 5.3 Data slide: where the data comes from and how it is handled
- **Sources:**
  - Public, logged-out posts and captions copied manually (Instagram, Facebook, TikTok).
  - The YouTube Data API (video titles, descriptions, comments).
  - Travel blogs.
  - Spots submitted in the app.
  - The OpenStreetMap gazetteer.
  - Our own GPS traces (for M4).
  - Check-ins and surveys (for M5).
  - Moderator approve/reject decisions (labels for M3).
- **Why not scrape everything:** the Instagram API allows 30 hashtags per 7 days and only the
  last 24 hours of media. The University of Sargodha is not eligible for TikTok's Research API.
  Logged-in scraping breaks the terms of service. So the collection is ethical and manual.
- **Ethics and privacy:** public content only, author handles **hashed**, snippets of 280
  characters or fewer, no images stored, and the Kaggle dataset kept **private**.
- **Annotation:**
  - Label Studio, with the model pre-annotating so humans correct rather than start from
    scratch.
  - Written guidelines; 2 annotators label a shared 20 %.
  - **Cohen's kappa ≥ 0.7** is required before training.
- **Dataset size:** a target of about **5,000** posts. A pilot round of 500 comes first.
- **Splits:**
  - 70 / 10 / 20, grouped by author so no author leaks between splits, and stratified by script.
  - The test set is **frozen**.
  - A region-held-out test (train on Swat, test on Galiyat).
  - Weak and synthetic labels go into training only. The test set is human-labelled gold only.

### 5.4 Training and deployment slide (MLOps)
```
Laptop: build datasets → bundle → Kaggle (free T4 GPU) notebooks
  → trained models + metrics → model registry (version, checksum, metrics)
  → ONNX int8 export → our VPS backend loads them
  → falls back to rules / heuristics if a model is missing
```
Tabular models (M3–M5) train on a CPU in minutes; M1 and M2 need a GPU.

### 5.5 Experiment plan slide
| ID | Experiment | Compares | Metric |
|---|---|---|---|
| E1 | NER | rules · mBERT · MuRIL · XLM-R · GPT/Gemini zero-shot & few-shot | F1 per script |
| E2 | Weak labels | with vs without weak labels | F1 vs annotation hours |
| E3 | Hidden/known | TF-IDF · XLM-R text · XLM-R + tabular | macro-F1 |
| E4 | Geolocation | gazetteer only · + geotags · + anchor / route hints | median error (m), Acc@1 km, Acc@5 km |
| E5 | Credibility | rule score · LightGBM · + check-ins | AUC, precision@k, ECE |
| E6 | End to end | top-k discovered spots checked in the field or by guides | % real and reachable, % not on Google / OSM |
| E7 | Mountain ETA | OSRM · OSRM × factor · M4 | MAE, MAPE |
| E8 | Re-route | random · greedy · our stability-constrained optimizer | plan stability, novelty, solve time |
| E9 | Usability | pilot users | SUS score, task success |

Report mean ± standard deviation over 3 seeds, use a paired bootstrap for significance, and
analyse 50 errors per model.

## 6. Other slides to include

- **Itinerary optimizer:** how a plan is built.
  - Multi-day TOPTW: each day starts where the previous day ended.
  - **Score** = interest match + credibility + popularity + a hidden-spot bonus, minus an access
    penalty for hard roads with a normal car.
  - **Steps:** filter (verified, in season, not hazard-blocked), then greedy insertion, then 2-opt,
    then swap.
  - **Pace presets:** relaxed, normal, packed.
  - **Re-route** keeps liked or locked spots for stability.
- **Safety by design:** verified-only spots, tiers, season gating, hazard override, offline,
  emergency screen, disclaimer. Link this to the Murree 2022 lesson.
- **Security and privacy:**
  - Hashed author IDs, argon2 password hashing, JWT with refresh-token rotation and reuse
    detection, rate limiting.
  - Audit log for every admin action.
  - Family sharing is opt-in, time-bound and revocable (PECA 2016 consent).
- **Business model:** commission on guides, jeeps and hotels; clearly labelled sponsored
  listings; B2B tools for tour operators; aggregated insights for tourism departments.
- **Timeline / roadmap:**
  - **Nov 2026:** system built and deployed. *(done)*
  - **Jan 2027:** dataset v0 (500 annotated posts) and baselines; the test set is frozen.
  - **Apr 2027:** M1–M3 v1 and the geocoder evaluation.
  - **May 2027:** field validation in Swat and Galiyat.
  - **Jun 2027:** full paper draft submitted, final demo.
- **Risks and mitigations:**

  | Risk | Mitigation |
  |---|---|
  | Data access limits | Manual ethical collection, plus YouTube and in-app submissions |
  | Too little labelled data | Weak labels, synthetic data, pre-annotation |
  | A fake or unsafe spot | Credibility model, human verification, field checks |
  | No signal in the mountains | Offline-first app |
  | Scope creep | Phase-2 features frozen |
  | LLM hallucination | The LLM never plans and never gives coordinates |

- **Likely questions** (a backup / Q&A slide):

  | Question | Answer |
  |---|---|
  | "Isn't this just ChatGPT?" | No. LLMs pass 0.6 % of planning constraints. We use our own optimizer and our own trained models. |
  | "Where does the data come from?" | Public logged-out posts, the YouTube API, blogs and our own users, under a written ethics policy. |
  | "How do you know a hidden spot is real?" | The credibility model, the moderator checklist, check-ins within 500 m, and field validation in May. |
  | "What if a spot is unsafe?" | Only verified spots are shown, with a safety tier, season gating, hazard override and a disclaimer. |
  | "How is this different from the Murree police app?" | That app is a safety directory for one city. Ours plans multi-day trips with verified hidden spots across regions. |
  | "Can you finish in time?" | The MVP is cut to 2 regions, Phase-2 is frozen, and the system is already live. |

---

## 7. Required slide order (about 45–50 slides)

1. **Title:** Unmapped, the tagline, the team's 3 names, the supervisor placeholder, University of
   Sargodha, BSSE FYP 2026–27. Full-bleed mountain hero.
2. **Agenda.**
3. **The story:** Malam Jabba → "Zero Point", the place Google Maps does not show.
4. **Problem:** four pain points (hidden knowledge, unrealistic plans, safety, connectivity).
5. **Market reality check:** the comparison table.
6. **What nobody does yet:** the gap, in one strong statement.
7. **Our solution:** four pillars (Discover · Plan · Re-route · Stay safe).
8. **Novelty and research gaps G1–G5.**
9. **"Not an API wrapper, not ChatGPT".**
10. **Team and responsibilities:** the 3-member dashboard (the cards described below).
11. **System architecture** diagram.
12. **Tech stack.**
13. Section divider: **Mobile app** (owner: Hassaan Khalid).
14–24. **Mobile screen slides** (the 12 groups in §3; groups may be merged to fit).
25. Section divider: **Admin panel** (owner: Ehtisham Haider).
26–29. **Admin screens** and the moderation workflow.
30. Section divider: **AI / ML** (owner: Ali Akbar).
31–41. **ML:** pipeline overview → M1 → M2 → M3 / M3b → M4 → M5 → data and ethics → annotation
   and splits → training and deployment → experiment plan.
42. **Itinerary optimizer.**
43. **Safety, security and privacy.**
44. **Current progress:** big-number stat slide (75 API tests, 31 app tests, 30 ML tests, 17
    docs, live backend and admin).
45. **Business model.**
46. **Timeline.**
47. **Risks and mitigations.**
48. **Research paper plan.**
49. **Summary / why approve:** 4 bullets (real problem, real gap, self-trained AI, already
    running).
50. **Q&A**, with the backup questions in the speaker notes.

(The order matters more than the exact count. If the deck grows past 50 slides, merge the screen
groups first.)

### The "team dashboard" slide (slide 10)
- Three large profile cards side by side, each with a circular photo placeholder, the name, a
  role badge, and an icon row for the tools they use.
- Under each card, list 4–5 responsibilities.
- Draw arrows or connectors showing how the three parts meet: ML produces candidates → the admin
  panel verifies them → the backend and app serve them to travellers.
- Optionally add a small progress bar per member (backend/app ✓ live, admin ✓ live, ML ✓ pipeline
  built, training on real data next).

## 8. Speaker notes
Every slide gets 60–120 words of speaker notes in simple English. The notes say what the
presenter says, and which team member presents (the screen sections go to their owner).

## 9. Deliverable
- One `.pptx` file named `Unmapped-FYP-Approval.pptx`, editable in PowerPoint and Google Slides.
- All text must be live text, not images.
- Screenshot placeholders must be individual shapes, so they are easy to replace.
- Use embedded fonts or safe fallbacks.
- Before finishing, check every slide for text overflow, overlapping shapes and contrast
  (white text only on the dark greens).
