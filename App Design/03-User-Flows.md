# User Flows

## F1 — First launch → first itinerary (happy path)
```mermaid
flowchart LR
  A[Splash] --> B{Session?}
  B -- no --> C[Onboarding x3] --> D[Register / Login]
  B -- yes --> E[Explore]
  D --> E
  E -->|Plan a trip / region card| F[Plan trip form]
  F -->|Start my journey| G[Generating… ≤3 s]
  G --> H[Itinerary: map + Day chips + stop cards]
  H -->|tap card/pin| I[Place detail]
  I -->|Navigate| J[Google Maps / OSM app]
  I -->|I visited ≤500 m| K[Check-in ✓ → credibility ↑]
```

## F2 — Re-route
```mermaid
flowchart LR
  H[Itinerary] -->|lock 🔒 favourites| H
  H -->|Re-route| S[Sheet: whole trip / Day N · keep %]
  S --> R[POST /reroute → version n+1]
  R --> H2[Updated itinerary, locked places kept, ≥1 new place]
```

## F3 — Offline
Itinerary → ⤓ Download → bundle saved (+ tiles if allowed) → no signal → My trips shows ✓ offline → opens from cache → check-ins queued → Profile › Sync (or auto) when online.

## F4 — Hidden-spot lifecycle (system + moderator)
Posts → ML discovery → candidate (credibility) → Admin queue → approve (checklist) → verified place → appears in itineraries → traveller check-ins raise credibility.

## F5 — Hazard
Moderator publishes alert → `/hazards/active` → itinerary banner. Danger-level alerts within 300 m remove the spot at the next generate or re-route.
