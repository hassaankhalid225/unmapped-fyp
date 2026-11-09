# ADR-0006: Only verified places enter itineraries
- **Status:** Accepted
- **Context:** Sending tourists to unverified remote locations is a safety and liability risk (Murree 2022 shows the cost of poor information).
- **Decision:** The planner reads only `verification_status = verified AND is_active`. Places within 300 m of an active `danger` alert are excluded. Seasonal months are respected.
- **Consequences:** Discovery has a human-in-the-loop cost (moderation). That cost becomes a research metric (verification rate, precision@k of the ML queue).
