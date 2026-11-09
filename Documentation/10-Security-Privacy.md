# Security & Privacy

## 1. Threat model (STRIDE summary)
| Threat | Example | Control |
|---|---|---|
| Spoofing | stolen token | 15-min JWT, rotating refresh tokens (stored as SHA-256 hashes), revoke on logout |
| Tampering | fake check-ins to boost a spot | server-side distance check (≤ 500 m), idempotency keys, rate limits, anomaly review in admin |
| Repudiation | moderator denies approving | `audit_logs` for every admin mutation |
| Information disclosure | another user's trips | every trip query is scoped by `user_id`. Returns 404, not 403 |
| DoS | trip-generation spam | `20/hour` limit on generate/reroute. Planner candidate cap (150) |
| Elevation of privilege | traveller calls admin API | `require_role()` dependency; admin login checks role |

## 2. Application security checklist (OWASP ASVS L1)
- [x] Argon2 password hashing; password policy (8+, letter + number).
- [x] HTTPS only in production (Caddy TLS); HSTS at proxy.
- [x] Pydantic validation on every input; Pakistan coordinate bounds.
- [x] SQLAlchemy parameterised queries (no string SQL with user input).
- [x] CORS allow-list from settings.
- [x] Secrets only via env. Startup fails in staging/prod if `JWT_SECRET`/`HASH_SALT` are defaults.
- [x] Problem+json errors without stack traces.
- [ ] Sentry with PII scrubbing (backlog).
- [ ] Dependency scanning in CI (Dependabot) (backlog).

## 3. Privacy by design
| Data | Why | Retention | Notes |
|---|---|---|---|
| Email, name | account | until deletion | `DELETE /users/me` hard-deletes |
| Trip start location | planning | with the trip | user can delete trips |
| Check-in location | verification | 12 months exact, then rounded to ~100 m | |
| Social post snippets | research/discovery | ≤ 280 chars, source URL not stored (hashed id) | public, logged-out only |
| Social author handles | count distinct authors | never stored raw. HMAC-SHA256 with secret salt | |
| Photos (Phase-2 albums) | user memories | **never leave the device** | |
| Live location (Phase-2 family share) | safety | session-bound, auto-expires | explicit opt-in, visible indicator, stop anytime |

## 4. Legal context (Pakistan) — not legal advice
- **PECA 2016 §16** prohibits using identity information without authorisation. We collect only what users give us, and with consent.
- **Personal Data Protection Bill** (draft, not enacted as of Nov 2026). We follow its principles anyway: consent, purpose limitation, data minimisation, deletion rights.
- Platform terms: no logged-in scraping, and official APIs are used where they exist (YouTube Data API). See `Research/07-Ethics-Data-Collection.md`.
- **Safety disclaimer** in app: hidden spots carry a safety tier and season. Users are told to check conditions locally and follow official advisories.

## 5. Parental / family location sharing (Phase 2) — design rules
1. The traveller (even if the parent installed the app) must actively start sharing.
2. Sharing is time-bound (trip dates) and shows a persistent indicator.
3. The traveller can pause or stop at any time, and the viewer is told.
4. Location is shared via an expiring link/token. Raw history is not stored after the trip.
5. Under-18 users need guardian consent at sign-up (Phase 2 policy).
