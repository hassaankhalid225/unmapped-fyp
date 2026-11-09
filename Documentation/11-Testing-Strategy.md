# Testing Strategy

## Pyramid
| Level | Scope | Tooling | Where | Target |
|---|---|---|---|---|
| Unit | planner, scoring, security, helpers, ML text/geo, pipelines | pytest | `services/api/tests/{planner,core,modules}`, `ml/tests`, `pipelines/test_*.py` | planner ≥ 90 % lines |
| Integration | API + real PostGIS + Redis (full flows) | pytest + httpx ASGI | `services/api/tests/integration` | all critical flows |
| Contract | mobile models parse real API JSON | flutter_test + fixtures from API | `apps/mobile/test/fixtures` | every model |
| Widget | key widgets render, states | flutter_test | `apps/mobile/test` | smoke per screen |
| E2E | admin login → approve candidate | Playwright | `apps/admin` (backlog) | happy paths |
| Performance | planner 150 spots × 5 days < 3 s; API p95 | pytest timing, k6 | `tests/planner`, `infra/k6` (backlog) | NFR-PERF |
| ML evaluation | F1/AUC/geocode error on held-out test set | `ml/` scripts | `Research/06-Experiment-Plan.md` | G1/G2 |
| UAT | 10–15 real travellers, SUS questionnaire | Google Forms | pilot | SUS ≥ 75 |

## Current status (2026-11-09)
- Backend: **20 tests passing** — 8 planner (feasibility, locks, determinism, re-route stability, single-day re-route, winter cap, performance, validation), 4 core security, 2 helpers, 6 integration (auth, refresh rotation, trip generate → re-route → versions → restore → offline bundle → ownership, places + check-in + review, moderation + hazards + audit).
- ML: 9 tests (normalisation, dedupe, promo, route hints, resolver, extractor, credibility rule, discovery merge, M3 training + monotonicity).
- Admin: typecheck + production build pass; manual Playwright smoke done.
- Mobile: model/formatter tests written against real API fixtures. **Run `flutter analyze && flutter test` locally**; Flutter was not available in the build environment.

## Rules
- Every bug fix adds a failing test first.
- Integration tests use a separate DB (`unmapped_test`) and are migrated and seeded per session.
- No network in unit tests. OSRM is disabled in tests, so the haversine fallback is used.
