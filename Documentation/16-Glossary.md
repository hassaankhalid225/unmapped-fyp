# Glossary

| Term | Meaning |
|---|---|
| **Spot / Place** | A point of interest stored in `places` |
| **Hidden spot** | A place mentioned by travellers/locals that was **not** in OSM/Google at discovery time (`is_hidden = true`) |
| **Candidate** | An unverified possible spot (from ML or a user) in `spot_candidates`, awaiting moderation |
| **Verified** | Approved by a moderator; only verified places appear in itineraries |
| **Credibility score** | 0–1 estimate (M3 + check-ins) that a spot is real, reachable and current |
| **Safety tier** | A = family-safe, B = some caution, C = experienced travellers only |
| **Anchor** | A known place mentioned next to a hidden spot ("Malam Jabba se 20 min upar") used for geolocation |
| **Route hint** | A text clue about distance/direction/mode ("20 min upar", "jeep track") |
| **Gazetteer** | List of known place names with coordinates (OSM + GeoNames + seeds) |
| **OPTW / TOPTW** | (Team) Orienteering Problem with Time Windows — choose and order places to maximise value within time limits |
| **Re-route** | Generate a new itinerary version that keeps locked places and part of the previous plan |
| **Plan stability** | Jaccard similarity between previous and new itinerary place sets |
| **Code-mixed** | Text mixing languages/scripts, e.g. Roman-Urdu + English + Urdu script |
| **Roman Urdu** | Urdu written in Latin letters ("jheel", "upar") |
| **NER** | Named-entity recognition: finding place names in text (model M1) |
| **OSRM** | Open Source Routing Machine — self-hosted road routing over OSM |
| **Offline bundle** | Everything a trip needs without network (itinerary, places, alerts, emergency numbers, tile bbox) |
| **ADR** | Architecture Decision Record |
