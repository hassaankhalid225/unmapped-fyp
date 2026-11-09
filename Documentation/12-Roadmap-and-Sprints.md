# Roadmap & Sprints

Two-week sprints. FYP-I = 7th semester (Nov 2026 – Feb 2027), FYP-II = 8th semester (Mar – Jun 2027).

## Milestones
| # | Milestone | Date | Exit criteria |
|---|---|---|---|
| M0 | Proposal approved | Nov 2026 | supervisor sign-off on refocused scope (hidden spots + realistic planning) |
| M1 | Foundation | Dec 2026 | ✅ repo, docs, API + planner + tests, admin, app skeleton (done 2026-11-09) |
| M2 | Dataset v0 | Jan 2027 | 1,500 posts collected and 500 annotated (κ ≥ 0.7), gazetteer for 2 regions |
| M3 | FYP-I demo | Feb 2027 | app → API → itinerary on seeded data; rule-based discovery → admin approval |
| M4 | Models v1 | Apr 2027 | M1 F1 ≥ 0.75, M3 AUC ≥ 0.85 on held-out data; ONNX in API |
| M5 | Field validation | May 2027 | 50 hidden candidates checked on the ground/with guides (Swat trip) |
| M6 | Pilot + paper | Jun 2027 | 50–100 pilot users, SUS; paper submitted |

## Sprint plan
| Sprint | Dates | Goal | Key tasks |
|---|---|---|---|
| S1 | 10–23 Nov | Proposal + foundation | ✅ docs, ✅ API, ✅ planner, ✅ admin, ✅ mobile scaffold; supervisor presentation; run Flutter locally |
| S2 | 24 Nov–7 Dec | Data collection starts | ethics note signed; manual collection sheet; YouTube collector; OSM gazetteer for Swat + Galiyat; Label Studio up |
| S3 | 8–21 Dec | Annotation + app polish | 500 posts annotated (2 annotators); app UI against App Design; offline download tested on device |
| S4 | 22 Dec–4 Jan | Baselines | rule extractor & TF-IDF baselines; GPT/Gemini zero-shot baseline; error analysis |
| S5 | 5–18 Jan | M1 v0 | fine-tune XLM-R on Kaggle; per-script metrics |
| S6 | 19 Jan–1 Feb | Integration | discovery → import → moderation loop; hazard parser; OSRM on VPS |
| S7 | Feb | FYP-I report + demo | report chapters 1–4; demo video |
| S8–S10 | Mar–Apr | Models v1 + M3/M4 | more data (1,500 annotated); M2/M3; consented GPS traces for M4 |
| S11 | May | Field validation | Swat trip, verify spots, collect visit durations |
| S12 | Jun | Pilot + paper | pilot study, SUS; paper writing; final report |

## Product backlog (prioritised)
1. Road geometry for legs (OSRM `/route` polylines).
2. Place photos (Google Places within quota + user uploads to object storage).
3. Search places by name in app.
4. Spot submission screen (backend exists).
5. Review screen after check-in (backend exists).
6. Map-drawn hazards in admin.
7. Urdu UI.
8. Phase 2: family share, group trips, guide marketplace, sponsored listings, on-device albums.
