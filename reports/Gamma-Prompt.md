# Gamma AI prompt

**How to use**
1. In Gamma choose **Create new > Generate > Presentation**, set about 27 cards, and paste the prompt below. If your plan allows fewer cards, choose **Paste in text** instead.
2. Gamma cannot see the app. Where a card says "Screenshot", upload the named picture from `Unmapped-Screenshots.zip`.
3. Check that Gamma did not add numbers or claims that are not in the prompt, such as an accuracy percentage.

---

```
Create a simple, clean Final Year Project presentation in English. Use easy words, short text and no Urdu. About 27 cards.

Style: white background, dark green (#1B4332) headings, amber (#F59E0B) highlights. Simple icons and tables. Do not create fake app screens; leave an image space where I write "Screenshot". Use only the facts and numbers below. Do not add any accuracy percentage or other statistic.

Project: Unmapped, "Discover the Pakistan maps don't show"
Team: Hassaan Khalid (mobile app and backend), Ali Akbar (machine learning), Ehtisham Haider (admin panel)
University of Sargodha, BS Software Engineering. Supervisor: Sir Summair Raza

SECTION 1: INTRODUCTION

Card 1. Title: Unmapped, an AI travel planner for hidden places. Team names and university.

Card 2. What the project is about
Many beautiful places in northern Pakistan are not on the map. Local people talk about them online, but travellers cannot find them.
- Find: AI finds place names in Urdu, Roman Urdu and English text
- Check: a person checks every place
- Plan: the app builds a day-by-day trip using checked places only
Screenshot: app-1-home

Card 3. What is new (six boxes)
- Places missing from the map
- Reads mixed Urdu, Roman Urdu and English
- Estimates a location from words like "20 min upar"
- Trust score plus human check
- Travel time adjusted for mountain roads
- An optimizer makes the plan, not a chatbot

Card 4. How we differ from other apps (table: App | What it offers | What we did not find in it | What Unmapped does)
- Travel.pk, Wonderplan | AI trip plans | Checked hidden places from local posts | Plans trips with checked hidden places
- Google Maps and Gemini | Maps and trip ideas | Places missing from Google data | Looks for places missing from the map
- Government tourism apps | Lists of known attractions | Discovery of new places | AI suggests new places, people check them
- Safe Tourism Murree | Safety information | Trip planning and hidden places | Safety alerts inside the trip planner

SECTION 2: MOBILE APP

Card 5. The mobile app (four pictures in a row)
Screenshots: app-1-home, app-4-map, app-3-place, app-6-trip-plan

Card 6. App functions: discover and plan (table: Function | What it does)
- Account | Register, log in, travel preferences
- Explore and search | Find places by name, type or on the map
- Place details | Photos, best months, safety level, reviews, directions
- Submit a spot | A traveller can suggest a new place
- Plan a trip | Start, destination, days, pace, budget, interests
- Re-route | Change part of the plan and keep the stops you like
- Budget | Estimated trip cost in rupees

Card 7. App functions: during the trip (table)
- Ready to go? | Warnings and a packing list
- Offline trip | A saved trip opens without internet
- Weather and alerts | Forecast, landslide and snow warnings
- Trip expenses | Who paid and who owes whom
- Group trip | Friends join with an invite code
- Family location | Share live location for a limited time
- Guides and bookings | See local guides and send a booking request

Card 8. What happens after "Start my trip" (four steps with pictures)
1. Choose start, destination, days and interests. Screenshot: app-5-plan-trip
2. See the plan: stops for each day with times, distance and cost. Screenshot: app-6-trip-plan
3. Change it: Re-route swaps places and keeps the stops you lock. Screenshot: app-7-re-route
4. Get ready: read warnings, pack, save offline. Screenshot: app-8-readiness

Card 9. How the system builds the trip (process diagram)
Request > Keep checked and safe places > Road time adjusted by model M4 > Visit time from model M5 > Optimizer picks the best stops and order > Plan shown in the app and saved offline

SECTION 3: MACHINE LEARNING

Card 10. The models we built (six boxes)
- M1 Place name finder: XLM-RoBERTa + CRF
- M2 Hidden or known: XLM-RoBERTa + map features
- M3 Trust score: LightGBM
- M3b Safety level A, B or C: LightGBM
- M4 Mountain travel time: LightGBM, live in the app
- M5 Visit time: LightGBM, live in the app

Card 11. Types of models we used (table: Type | Model | Where | For what)
- Transformer language model | XLM-RoBERTa (base) | M1 and M2 | Reading Urdu, Roman Urdu and English text
- Classic machine learning | LightGBM (decision trees) | M3, M3b, M4, M5 | Scores and times from number tables
- Chat-style LLM | Qwen2.5, 1.5B | Comparison only | Testing if an LLM can find place names
- Simple models | BiLSTM-CRF, TF-IDF with logistic regression, rules | Comparison only | Checking our models against simpler ones
Note: the app does not use any chat-style LLM.

Card 12. Why XLM-RoBERTa and LightGBM (two columns)
XLM-RoBERTa for text: already trained on 100 languages including Urdu and Roman Urdu; understands a word from the words around it; one model for all three ways of writing; runs on a normal CPU. Not chosen: English-only BERT, because it does not know Urdu.
LightGBM for numbers: works well on small tables; trains in minutes and answers fast; shows which inputs matter most; accepts rules, for example more people mentioning a place never lowers its score. Not chosen: a deep network, because it needs much more data.

Card 13. Inside the models (two tables)
Text models: Model | Parameters | Layers | Epochs trained | Learning rate | Batch size
- M1 XLM-RoBERTa + CRF | 278 million | 12 | 4 (limit 8) | 0.00003 | 16
- M2 XLM-RoBERTa + features | 278 million | 12 | 5 (limit 6) | 0.00002 | 16
LightGBM: Model | Trees | Leaves per tree (limit) | Inputs
- M3 | 336 | 15 | 10
- M3b | 294 | 15 | 9
- M4 | 348 | 31 | 13
- M5 | 304 | 31 | 10

Card 14. Real data we collected (bar chart)
658 real texts: UCI Roman Urdu data set 304, Urdu Wikipedia 197, Wikivoyage English 157
872 known places from OpenStreetMap
Public sources with open licences. No names or usernames are kept.
Next to collect, after approval: 5,000 public travel posts, 200 GPS trips, 1,000 recorded visits

Card 15. Our data pipeline (eight steps)
Collect > Clean (remove links and usernames, split hashtags) > Unify spelling (jhil, jeel, jheel become jheel) > Remove copies > Label > Train > Discover places > Check in the admin panel

Card 16. What each model does (table: Model | What goes in | What comes out)
- M1 | A sentence | Place, nearby known place, direction words
- M2 | Place name, nearby words, map match | Hidden, known or not a place
- M3 | Number of people, photos, ad-like words | Trust score from 0 to 1
- M3b | Height, access and season | Safety level A, B or C
- M4 | Vehicle, month, hour, height gain | Adjusted driving time
- M5 | Place type, group size, pace | Minutes needed

Card 17. How the models work with the real app (two flow diagrams)
Path 1, finding new places: Travel text > M1 and M2 > Locate on map > M3 and M3b > Admin check > App
Path 2, planning a trip (live): User request > Road time > M4 and M5 > Optimizer > Trip plan

Card 18. Models we compared (bar chart, F1 score for M1)
Rules only 0.89; LLM without examples 0.50 (20 sentences); LLM with 5 examples 0.66 (12 sentences); BiLSTM-CRF 1.00; XLM-RoBERTa + CRF 1.00
M2: TF-IDF + logistic regression 1.00; XLM-RoBERTa 0.99
Keep this note on the card: "Practice data: sentences and records we generated ourselves. These scores show that training works. They are not real-world accuracy."

Card 19. Precision, recall and F1 (two tables)
Model | Data | Precision | Recall | F1
- M1 | Training | 1.00 | 1.00 | 1.00
- M1 | Test | 1.00 | 1.00 | 1.00
- M2 | Training | 1.00 | 1.00 | 1.00
- M2 | Test | 0.99 | 1.00 | 0.99
Model | Test score | Compared with
- M3 | AUC 1.00 | -
- M3b | F1 0.82 | -
- M4 | 9.9% average error | 23.8% with normal map time
- M5 | 15 minutes average error | 24 minutes with a simple average
Keep the same note, and add: "Accuracy on unseen real posts: not measured yet."

Card 20. Results on real text so far
Big numbers: 658 real texts read, 42 possible places found, about 1 in 3 were real, useful places in our first quick check
Places found: Kundal Lake, Utrot Valley, Bandar Point, Kalabin Waterfall
How we will measure accuracy: M1 with F1 score, M2 with macro-F1, M3 by separating real and false places, M4 and M5 by time error
Note: accuracy on real posts is not measured yet. It comes after two people label the test posts.

SECTION 4: ADMIN PANEL (picture on the left, three short points on the right)

Card 21. Dashboard. Summary cards, charts, same database as the app. Screenshot: admin-1-dashboard
Card 22. Verification. See the original text and location; five checks (sources, location, safety, season, land rights); approve or reject. Screenshot: admin-2-verification
Card 23. Tourist spots. Map and table; add, edit, delete; changes show in the app. Screenshot: admin-3-spots-map
Card 24. Safety alerts. Publish landslide, snow, flood or road alerts; travellers see them; serious alerts remove nearby stops from new trips. Screenshot: admin-4-safety-alerts
Card 25. AI models and activity record. Models in use; audit log of who changed what; login for admins and moderators only. Screenshots: admin-5-ai-models, admin-6-audit-log

SECTION 5: CONCLUSION

Card 26. Done and next
Done: app on our live server; admin panel on the same database; six models trained (version 1); M4 and M5 in the trip planner; first 42 possible places found
Next: collect real posts after approval; label with two people; train again and report real accuracy; record real trips; check places in the field

Card 27. Thank you. Questions?
```
