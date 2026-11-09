# Supervisor Presentation — Talking Points

1. **Honest market check.** Pakistan already has AI itinerary tools (Travel.pk, Wonderplan, Google Gemini) and government apps (KP Tourism, Visit GB, Magnificent Punjab, Murree Police's Safe Tourism app, launched March 2026). They are either generic LLM plans or directories and safety apps.
2. **What nobody does.** None of them shows places that **aren't on Google Maps at all**, like Malam Jabba's Zero Point, which we only found through a local. That knowledge lives in Urdu/Roman-Urdu posts and with locals.
3. **Our core.** A **self-trained** pipeline that detects, geolocates and verifies those hidden spots from code-mixed social text, then a **mountain-aware optimizer** that turns them into feasible day-by-day plans with re-routing.
4. **Research gap.** Planning benchmarks (TravelPlanner, ITINERA, TripCraft) are urban and data-rich. GPT-4 passes only 0.6 % of TravelPlanner's constraints. So **the optimizer plans and our models score**; the LLM only helps with labelling and language.
5. **Publishable asset.** A new annotated Urdu/Roman-Urdu tourism dataset plus models (Paper 1).
6. **Safety.** Verified-only spots, safety tier, season gating, hazard alerts and offline mode, because of incidents like Murree 2022.
7. **Scope discipline.** Group chat, family tracking, hotel ads and photo albums are **Phase 2**. They exist in Polarsteps, Life360 and Wanderlog and carry no research value.
8. **Business path.** Guide/jeep booking commission, labelled sponsored listings, B2B for tour operators, and data for tourism departments.
9. **Progress already.** Repo, documentation, working backend + optimizer (20 automated tests incl. end-to-end on PostGIS), admin moderation panel, mobile app scaffold, ML pipeline baseline.

## Likely questions → answers
| Question | Answer |
|---|---|
| "Isn't this just ChatGPT?" | No. LLMs fail constraint planning (0.6 %). We train our own NER/classifier/credibility models and use an optimizer. |
| "Where will data come from?" | Public logged-out posts, YouTube API, blogs, our own users; ethics doc in Research/07. |
| "How do you know a hidden spot is real?" | Credibility model + moderator checklist + check-ins within 500 m + field validation in May. |
| "What if it's unsafe?" | Only verified spots, safety tier, season gating, hazard override, disclaimer. |
| "What's unique vs Murree app?" | The Murree app is a safety directory for one city. Ours plans multi-day trips with verified hidden spots across regions. |
| "Can you finish in time?" | MVP is cut to 2 regions; Phase-2 features frozen; foundation already built and tested. |
