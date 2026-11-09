# ADR-0002: Modular monolith (FastAPI) instead of microservices or BaaS
- **Status:** Accepted
- **Context:** The university requires a custom backend (not "API glue"). The team is small and the budget near zero. Supabase/Firebase would hide the spatial and planning logic.
- **Decision:** One FastAPI service split into modules (`app/modules/*`), each with router/service/repository/models. The planner is a pure-Python package with no I/O.
- **Consequences:** Simple deploy and fast iteration. Modules can be extracted later (e.g. planner or ML inference as a service) because boundaries are enforced by convention and reviews.
