# ADR-0004: LLMs never produce coordinates or final itineraries
- **Status:** Accepted
- **Context:** LLM agents pass only ~0.6 % of TravelPlanner constraint checks, and they hallucinate places and coordinates. The supervisor requires a self-built ML model.
- **Decision:** Itineraries come from the OPTW optimizer. Coordinates come from the gazetteer, geotags, anchors and human verification. LLMs may only help with weak labelling, parsing user intent and writing descriptions.
- **Consequences:** Plans are feasible and explainable. The research contribution is the trained models and the dataset, not prompt engineering.
