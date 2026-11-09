# Risk Register

| ID | Risk | Likelihood | Impact | Owner | Mitigation | Trigger / contingency |
|---|---|---|---|---|---|---|
| R1 | Supervisor rejects "not unique" (competitors exist) | M | H | Lead | Present the honest competitor scan + the hidden-spot research gap (Research/03) | If rejected, narrow to the research core (dataset + model) with the app as demonstrator |
| R2 | Not enough social data (API limits, ToS) | H | H | ML | Mixed sources: manual public posts, YouTube API, blogs, in-app submissions; weak labelling | < 1,000 posts by Jan → add travel-blog crawling and student survey of local knowledge |
| R3 | Annotation quality low (κ < 0.7) | M | H | ML | Clear guidelines, pilot round of 50, adjudication | Re-train annotators; simplify labels |
| R4 | Wrong/unsafe hidden spot shown | M | H | Lead | Verified-only in itineraries, safety tier, season, disclaimers, hazard override | Remove spot instantly (admin deactivate) |
| R5 | Scope creep (group chat, tracking, ads…) | H | M | Lead | Phase-2 list frozen; changes need supervisor approval | Cut features, never cut tests/research |
| R6 | Map/API costs | M | M | Backend | OSM + OSRM self-hosted; Google only within free quota | Disable Google photos |
| R7 | GPU unavailable for training | L | M | ML | Kaggle 30 h/week free; smaller model (distil-mBERT) | CPU-trainable LightGBM baselines still give results |
| R8 | Team member drops out | M | M | Lead | Modular repo + AGENTS.md so anyone (or an AI agent) can pick up any module | Re-assign by module |
| R9 | Field validation trip not possible (weather/security) | M | M | Lead | Partner with local guides via phone/WhatsApp photos with GPS | Use crowd check-ins only |
| R10 | Legal/privacy complaint | L | H | Lead | No raw handles, no images, public data only, deletion endpoint | Delete source data on request |
