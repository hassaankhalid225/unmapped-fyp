# Competitor Analysis (reality check — 30 Oct 2026)

**Verdict:** "First AI travel planner for Pakistan" is **false**. AI itineraries for Pakistan already exist (Travel.pk, Wonderplan, Google Gemini), and so do government directory and safety apps. The **open space** is *verified hidden-spot discovery from local-language social content + realistic mountain-aware planning*.

## 1. Pakistan
| App / platform | Type | Has | Lacks (our opening) |
|---|---|---|---|
| Travel.pk trip planner (TechAbout Pvt Ltd) | free AI itinerary | day-by-day plan, PKR budget, domestic + international | estimates only; no hidden spots, map optimisation, offline, road alerts |
| Wonderplan.ai (Pakistan pages) | AI itinerary | Pakistan itineraries, reorder places | generic; no local data, no mountain realism |
| Google Search AI / Maps (Gemini) | big-tech AI | itineraries, screenshot-to-list, Ask Maps | features US/English-first; cannot show places not on Google |
| KPTourism (KPCTA, 2019) | govt app | attractions, packages, blogs, tourist registration | directory, no planning |
| Visit GB | govt app | attractions, hotels, events, rent-a-car | directory, no planning |
| DTS Gilgit-Baltistan | regulator portal | licensed guides/operators, trekking permits | *data source* for guide verification |
| Magnificent Punjab (PITB, Sep 2025) | govt app | 170 sites; claimed AR/VR, chatbot, booking | 3.6★ (20 reviews), 5K+ downloads, crash complaints; booking/AR unverified |
| Punjab Tourism (PITB, 2020) | govt app | 511 sites, nearby search | directory |
| TDCP app | govt booking | resorts/tours (Kalar Kahar, Patriata, Murree) | booking only |
| **Safe Tourism Murree** (Murree Police, launched 1 Mar 2026) | safety app | AI chatbot, police/1122/traffic/PMD in one place, directory, live weather/traffic, women police station, "Text to DPO" | **no itinerary, no hidden spots, Murree only, Android only**; features are police claims (downloads/ratings not verifiable) |
| FindMyAdventure → GoZayaan | tour marketplace | 150+ operators, 300+ hotels, packages | packages, not DIY planning |
| Bookme, Sastaticket, Pakrism | OTAs / packages | tickets, hotels, tours | possible booking partners |
| Student proposals ("TravelTailor", "SafarSmart PK") | ideas | "AI itinerary for Pakistan" | **same idea already proposed — differentiation is essential** |

Context: court directives cap Murree at about 8,000 vehicles/day (12,000 at peaks such as New Year). In the January 2022 Murree tragedy, 22–23 people died in their cars. The inquiry found weather warnings were not shared publicly. Both support the hazard-aware design.

## 2. Global
| Product | Covers our features |
|---|---|
| Wanderlog | itinerary, map, group planning, route optimisation + offline (Pro ≈ USD 40/yr) |
| Layla.ai (ex Roam Around) | AI itinerary + experts + booking |
| Mindtrip, Stippl | AI itinerary, map, budget, group, expense split |
| Google Gemini in Maps/Search | itineraries, screenshot lists (incl. "hidden spots from reels") |
| Polarsteps | auto GPS tracking, photos by location, family live share → **our albums idea ≈ exists** |
| Life360 | family location → **parental tracking exists** |
| Atlas Obscura | curated hidden wonders (thin Pakistan coverage) |
| Komoot | hiking routes, offline |
| TripIt, Hopper | trip organisation, price prediction |

## 3. Feature-by-feature novelty
| # | Feature | Status | Keep in MVP? |
|---|---|---|---|
| 1 | start/destination/days → "Start my journey" | commodity | yes (UX) |
| 2a | day-wise main spots | commodity | yes |
| **2b** | **hidden spots from social posts** | **partially novel** (Urdu/Roman-Urdu + verification + unnamed-place geocoding = novel) | **core** |
| 3 | route, weather, photos, reviews | commodity | yes (via OSRM/Open-Meteo) |
| 4 | map + cards | commodity | yes |
| **5** | **re-route with realistic time** | **semi-novel** (mountain-aware times + stability) | **core** |
| 6 | sponsored hotels | business model | Phase 2 |
| 7 | group + chat | commodity | Phase 2 |
| 8 | parental tracking | commodity + legal risk | Phase 2 (consent design) |
| 9 | auto photo albums by place | commodity | Phase 2 |
| 10 | profile/history/admin | boilerplate | yes |

**About 1.5 of 10 features are novel**, so the proposal must be built around 2b and 5.

## Sources
- [Travel.pk trip planner](https://travel.pk/trip-planner/) · [Wonderplan Pakistan](https://wonderplan.ai/itineraries/pakistan/3-days)
- [ProPakistani — Murree safe tourism app (2 Mar 2026)](https://propakistani.pk/2026/03/02/murree-launches-ai-powered-tourist-safety-app/) · [APP](https://www.app.com.pk/domestic/murree-police-unveil-ai-powered-safe-tourism-app-under-punjab-cms-vision/) · [The Nation](https://www.nation.com.pk/02-Mar-2026/murree-police-launches-world-class-safe-tourism-app-cm-maryam-nawaz-s-vision)
- [Magnificent Punjab — Play Store](https://play.google.com/store/apps/details?id=pk.pitb.gov.magnificentPunjab&hl=en) · [ProPakistani (Sep 2025)](https://propakistani.pk/2025/09/26/punjab-to-launch-new-tourism-app-with-170-popular-spots/)
- [Daily Times — KP tourism app](https://dailytimes.com.pk/423729/pakistans-first-tourism-mobile-app-launched-by-kp-govt/) · [Visit GB — App Store](https://apps.apple.com/au/app/visit-gb-gilgit-baltistan/id1640204418) · [TDCP — App Store](https://apps.apple.com/us/app/tdcp/id6763981273)
- [TechCrunch — Google vacation planning (Mar 2025)](https://techcrunch.com/2025/03/27/google-rolls-out-new-vacation-planning-features-to-search-maps-and-gemini) · [Croma — Gemini screenshots](https://www.croma.com/unboxed/gemini-in-google-maps-can-help-you-plan-trips-using-screenshots)
- [Polarsteps](https://www.polarsteps.com/travel-tracker) · [Wanderlog route optimisation](https://help.wanderlog.com/hc/en-us/articles/13545624787867-Optimize-route) · [Layla](https://layla.ai/) · [Stippl](https://www.stippl.io/)
- [TravelTailor proposal (Scribd)](https://www.scribd.com/document/832879201/Project-Proposal) · [SafarSmart PK idea](https://www.turbostarter.dev/ideas/ai/safarsmart-pk)
- [Dawn — Murree tragedy](https://www.dawn.com/news/1668397) · [Gulf News — inquiry](https://gulfnews.com/world/asia/pakistan/government-failures-led-to-pakistan-tourist-snow-storm-deaths-report-says-1.85118962)
