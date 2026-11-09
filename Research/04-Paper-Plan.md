# Paper 1 Plan

**Working title:** *Discovering and Verifying Hidden Tourist Spots from Code-Mixed Urdu/Roman-Urdu Social Media in Data-Scarce Mountain Regions*

## Contributions
1. **Dataset:** ~5,000 travel posts/captions/comments/vlog descriptions about Swat and Galiyat (Urdu, Roman-Urdu, English, mixed). Annotated with PLACE/ANCHOR/ROUTE_HINT spans, hidden/known/not-a-place, and tourist-worthiness. Released with hashed authors and no images.
2. **Models:** fine-tuned XLM-R NER (M1) and hidden-spot classifier (M2) with tabular OSM-match features.
3. **Geolocation of informal places:** anchor + route-hint + geotag resolver with uncertainty. Evaluated against field-verified coordinates.
4. **Credibility scoring:** monotone LightGBM (M3) and precision@k of the moderation queue.
5. **End-to-end validation:** share of surfaced hidden spots confirmed real and reachable (field/guide check), and integration in a deployed planner.

## Outline
1. Introduction — hidden local knowledge; Malam Jabba "Zero Point" example; contributions.
2. Related work — itinerary planning & LLM planners; POI discovery; Urdu NLP.
3. Dataset — sources, ethics, annotation scheme, agreement (κ), statistics per script.
4. Method — normalisation → M1 → M2 → geocoder → clustering → M3 → human verification.
5. Experiments — baselines, metrics, ablations (Research/06).
6. Field validation & deployment.
7. Limitations & ethics — transliteration linking, regional coverage, safety.
8. Conclusion.

## Target venues (check deadlines in S2)
- Workshops: WNUT (noisy user-generated text), LoResMT / low-resource NLP workshops at ACL venues, SIGSPATIAL LocalRec / UrbComp.
- Journals: *PeerJ Computer Science*, *IEEE Access*, *ISPRS IJGI* (MDPI), *Information Processing & Management*.
- Local: IEEE ICECCE / FIT Islamabad / NUST conferences (good first venue).

## Timeline
| When | Output |
|---|---|
| Jan 2027 | dataset v0 (500 annotated), baselines |
| Apr 2027 | M1/M2/M3 v1, geocoder evaluation |
| May 2027 | field validation |
| Jun 2027 | full draft, submission |
