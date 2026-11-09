# Research Gaps We Claim

| # | Gap | Evidence | Our contribution |
|---|---|---|---|
| G1 | No itinerary benchmark/dataset for **mountainous, data-sparse, developing-country** tourism | TravelPlanner, ITINERA, TripCraft, UTP-Bench are all urban, data-rich | Swat + Galiyat dataset of places, travel times and visit durations |
| G2 | No hidden/long-tail POI discovery from **code-mixed Urdu / Roman-Urdu** text | POI discovery work is English/Chinese and geotag-based; Urdu NER datasets are not tourism-focused | Annotated corpus + fine-tuned XLM-R NER + hidden/known classifier (M1, M2) |
| G3 | **Unnamed/informal places** ("Zero Point", "upar wala view point") are hard to geolocate | Gazetteers only cover named, mapped places | Anchor + route-hint + geotag resolver with uncertainty radius, evaluated against field-verified points |
| G4 | OSRM/Google ETAs are biased on **mountain roads** | Hill roads, jeep tracks and seasonal closures | Learned residual model (M4) feeding the optimizer |
| G5 | **Credibility & safety** of social-media-derived places is unstudied | LLM hallucination, promotional posts, outdated info | Monotone LightGBM credibility model (M3) + human-in-the-loop verification metrics |

## Primary paper (Paper 1) = G2 + G3 + G5
"Discovering and Verifying Hidden Tourist Spots from Code-Mixed Urdu/Roman-Urdu Social Media in Data-Scarce Mountain Regions."
Why this one: the dataset alone is publishable, it needs a self-trained model (a university requirement), and the experiments are clean (rules vs TF-IDF vs XLM-R vs GPT/Gemini zero-shot).

## Secondary (future / thesis chapter) = G1 + G4
"Learning travel time and visit duration for itinerary planning on mountain roads" plus a hazard-aware, stability-constrained re-planning evaluation (plan stability vs novelty).

## What is NOT a contribution (don't claim it)
- "First AI travel app for Pakistan" (false).
- Using GPT to write itineraries.
- Group chat, live tracking, albums, booking (commodity).
