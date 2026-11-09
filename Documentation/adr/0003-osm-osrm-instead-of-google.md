# ADR-0003: OpenStreetMap + self-hosted OSRM for routing/maps
- **Status:** Partly superseded on mobile (2026-11-10). The owner chose Google Maps, Routes and Places for the app, at Google's prices. The app falls back to OSM when no key is set. The backend planner still uses OSRM. Google map tiles cannot be downloaded ahead, so FR-OFF-01 (offline map tiles) only holds on the OSM fallback.
- **Original status:** Accepted
- **Context:** Google Maps Platform removed the USD 200 monthly credit (Mar 2025). Matrix calls for every itinerary would cost money, and hidden spots aren't on Google anyway.
- **Decision:** Self-host OSRM on the Pakistan Geofabrik extract for the duration matrix. Use OSM-based tiles. Use Google Places only for photos and reviews of known places within the free quota.
- **Consequences:** Near-zero routing cost and full control (we can apply M4 corrections). We maintain the OSRM container and update the extract monthly. The haversine fallback keeps the system working without OSRM.
