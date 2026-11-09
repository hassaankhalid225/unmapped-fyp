# Annotation Guidelines v0.1 (M1 NER + M2 classes)

Tool: Label Studio with `Code Base/ml/annotation/label_studio_ner.xml`. Two annotators share 20 % overlap. Target Cohen's κ ≥ 0.7. Disagreements are adjudicated by the lead.

## 1. Span labels
| Label | Mark… | Examples |
|---|---|---|
| **PLACE** | the name of a specific visitable spot (named or informal) | "**Zero Point**", "**Jarogo waterfall**", "**upar wala view point**", "**زیرو پوائنٹ**" |
| **ANCHOR** | a well-known place used as a reference | "**Malam Jabba** se 20 min upar", "near **Chuprial**" |
| **ROUTE_HINT** | distance/time/direction/mode clue | "**20 min upar**", "**jeep track**", "**chairlift ke peeche**", "**1 hour trek**" |

Rules:
- Include head words (point, lake, jheel, aabshar, top, meadow) in the PLACE span. Exclude particles (se, ke, ka, the).
- Hotels, shops and restaurants are PLACE only when the text recommends them as a destination. Otherwise leave them unlabelled.
- Cities and towns are ANCHOR, not PLACE, unless the post is about visiting the town itself.
- Do not label people, hashtags-only text or brand names.
- A spelling variant is still the same label: "jheel / jhil / jeel".

## 2. Per-PLACE classes
| Field | Values | Rule |
|---|---|---|
| hidden | `hidden` / `known` / `not_a_place` | `known` if the name is found on Google Maps or OSM within 5 km of the anchor (check with the tool link). `not_a_place` for metaphors ("heaven on earth") |
| worthy | `tourist_worthy` / `not_worthy` | worthy = a traveller would plausibly go there for its own sake |

## 3. Post-level
`script`: roman_urdu / urdu / english / mixed.

## 4. Examples
1. "Malam Jabba se 20 min upar Zero Point gaye, kya view tha"
   → ANCHOR[Malam Jabba], ROUTE_HINT[20 min upar], PLACE[Zero Point]{hidden, worthy}
2. "Best hotel in Mingora, book now 50% off" → no PLACE (promotional), ANCHOR[Mingora]
3. "مالم جبہ کے اوپر زیرو پوائنٹ سے پورا سوات نظر آتا ہے" → ANCHOR[مالم جبہ], ROUTE_HINT[کے اوپر], PLACE[زیرو پوائنٹ]{hidden, worthy}, ANCHOR[سوات]

## 5. Quality process
1. Pilot round: 50 posts each, then a meeting to fix ambiguities and bump the guideline version.
2. Weekly κ on overlap. Below 0.7 → re-train annotators.
3. Optional LLM pre-annotation. Annotators must correct every span, and we report results with and without it.
