# Unmapped: Admin panel (Next.js 15)

A **demo prototype** with no login. All data is sample data from `src/data/demo-data.ts`; changes are saved only in the visitor's browser (localStorage). It does not read or change the live database.

```bash
npm ci
npm run dev                     # http://localhost:3000
npm run typecheck && npm run build
```

> Do not connect this panel to the live backend before a login is added again.
> The earlier panel, with a login and connected to the backend, is in git at commit `c705126`.

## Structure
```
src/
  app/(admin)/                 14 pages: dashboard, spots, verification, destinations, routes, services,
                               hazards, users, ai-ml, data-quality, reports, payments, audit-logs, settings
  components/                  layout shell, maps (Leaflet), charts (Recharts), ui primitives (Radix)
  components/providers/        demo store (state, actions, browser storage) and theme
  data/demo-data.ts            sample data
  lib/constants.ts             sidebar items, role labels, permissions (single source of truth)
  lib/session.ts               fixed demo administrator
  schemas/ · types/            form validation (Zod) and types
```
