# ADR-0005: Flutter stack — Riverpod, go_router, Hive, flutter_map
- **Status:** Accepted
- **Context:** The app needs a fast, testable, offline-first client. The team already knows Flutter.
- **Decision:** Riverpod 2 (no codegen) for state, go_router for declarative auth-aware routing, Hive CE for offline JSON cache, flutter_secure_storage for tokens, flutter_map (OSM) for maps.
- **Consequences:** No build_runner step, so builds are faster and simpler for new contributors. Models are hand-written and checked by contract tests against real API fixtures.
