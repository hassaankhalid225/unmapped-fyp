# Seed data (DEMO)

These files load demo regions and places for local development and the FYP demo.

- Coordinates are **approximate** (±200 m) and only good enough for development.
- Places marked `"is_hidden": true` are **demo placeholders** used to show the hidden-spot UX. Field-verify every one of them before a public release (see `Research/07-Ethics-Data-Collection.md`).
- Fill in fees and opening hours from official sources before the pilot.

Load with: `python -m scripts.seed` (from `services/api`).
