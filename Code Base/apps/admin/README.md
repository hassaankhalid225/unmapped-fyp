# Unmapped — Admin panel (Next.js 15)

Moderators verify hidden-spot candidates, manage places and publish hazard alerts. Admins also manage users and read the audit log.

```bash
cp .env.example .env.local      # API_URL=http://localhost:8000/api/v1
npm install
npm run dev                     # http://localhost:3000  (local demo login: admin@unmapped.pk / 1234; on the server the password is ADMIN_PASSWORD in .env)
npm run typecheck && npm run build
```

## Structure
```
src/
  config/site.ts · nav.ts      branding, API URL, enum lists, sidebar items (single source of truth)
  lib/api/server.ts            server-side fetch with httpOnly-cookie bearer token
  lib/api/types.ts             mirrors backend schemas
  middleware.ts                redirects to /login without a session
  app/login/                   login page + server actions (sets cookie, role check)
  app/(dashboard)/             dashboard · candidates · places · hazards · users · audit
  components/                  sidebar, ui primitives (PageHeader, StatCard, Badge, Empty)
```
Mutations are **Server Actions**, so the token never reaches browser JavaScript.
