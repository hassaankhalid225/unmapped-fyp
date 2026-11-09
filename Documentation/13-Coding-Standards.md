# Coding Standards

## General
- English identifiers and comments. UI copy goes in the strings files.
- Small functions, early returns, no dead code, no commented-out code.
- No magic values. Put them in constants or config (AGENTS.md §4).
- Every public function has a type signature. Keep docstrings short and explain *why*.

## Python (api, ml, pipelines)
- Python 3.11+, `ruff` (lint + format, 110 cols), `mypy --strict` for `app/planner`.
- Async all the way in the API. No blocking I/O in request paths.
- Layering: router → service → repository. Routers hold no business logic. Repositories hold no business rules.
- Raise typed `AppError` subclasses. Never return error dicts manually.
- Enums only from `app/core/enums.py`; DB enums via `pg_enum()` (stores values).

## Dart (mobile)
- `flutter_lints` + `analysis_options.yaml`. Single quotes, `const` everywhere possible, `prefer_final_locals`.
- Screens and widgets ≤ ~200 lines. Extract widgets instead of helper methods that return widgets when they have state.
- Never use `Color(0x…)`, raw strings, raw paths or raw durations in features.
- Riverpod: read in callbacks, watch in build, `select` for slices.

## TypeScript (admin)
- `strict`. Server components by default. `"use client"` only when needed.
- Data access only via `lib/api/server.ts`. Types in `lib/api/types.ts` mirror backend schemas.

## Git
- Branches `feat/…`, `fix/…`, `docs/…`, `chore/…`. Conventional Commits.
- PRs are small (< 400 lines diff) and include tests and doc updates (Definition of Done in AGENTS.md §8).
- `main` is always deployable. CI must be green.

## Code review checklist
- [ ] Requirement ID referenced (e.g. FR-TRIP-03).
- [ ] No duplicated constants. Config is in the right single place.
- [ ] Error paths handled and tested.
- [ ] No N+1 queries (`selectin` loading or joins).
- [ ] Privacy: no raw handles or extra personal data logged.
