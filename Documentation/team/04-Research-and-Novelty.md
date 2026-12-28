# Unmapped: Research Work and Novelty

**Research title:** Discovering and Verifying Hidden Tourist Spots from Code-Mixed Urdu/Roman-Urdu Social Media in Data-Scarce Mountain Regions
**Team:** Hassaan Khalid, Ali Akbar, Ehtisham Haider, University of Sargodha

## 1. The problem

Many good places in northern Pakistan are not on Google Maps. Local people know them and mention them online. On a trip to Malam Jabba, a local showed us "Zero Point", a viewpoint we could not find on the map.

Finding such places by computer is difficult:

1. Posts mix Urdu, Roman Urdu and English.
2. Roman Urdu has no fixed spelling.
3. Locations are indirect, such as "20 minutes above Malam Jabba".
4. Posts can be false, old or advertisements.

## 2. Research question

> Can we find hidden tourist places in mixed-language posts, estimate where they are, and decide which ones to trust?

## 3. What we studied

**Existing apps**

| App | What it offers | What we did not find in it |
|---|---|---|
| Travel.pk, Wonderplan | AI trip plans | Verified hidden places from local posts |
| Google Maps and Gemini | Maps, trip ideas | Places missing from Google's data |
| Government tourism apps | Lists of known attractions | Discovery of new places |
| Safe Tourism Murree | Safety information | Trip planning and hidden places |

**Existing research**

| Topic | Finding |
|---|---|
| AI travel planning | In TravelPlanner (2024), GPT-4 agents met all limits in only 0.6% of plans |
| Language model + solver | A 2025 study reached 93.9% by adding a formal solver |
| Finding places from social media | Mostly English or Chinese, and mostly GPS-tagged photos |
| Urdu language processing | Datasets exist, but we found none for tourism in Roman Urdu |

## 4. Research gaps

| Gap | Our answer |
|---|---|
| No Roman Urdu tourism dataset found | Build and label one |
| Unnamed places are hard to locate | Use an anchor place, route hint and GPS tags, with an uncertainty radius |
| Trust in places from social media is little studied | A credibility model plus human checking |
| Map travel times can be wrong on mountain roads | A model that corrects them |
| Travel planning tests use cities with rich data | Test on Swat and Murree/Galiyat |

## 5. Our method

1. Collect public text and clean it.
2. Find place names, anchors and route hints.
3. Classify each place as hidden, known or not a place.
4. Estimate its location and uncertainty.
5. Merge repeated mentions and score credibility.
6. A person approves or rejects it.
7. The trip planner uses approved places only.

## 6. Work completed

- [x] Study of competing apps and earlier research
- [x] Research gaps, experiment plan and labelling rules
- [x] Data protection plan
- [x] Full pipeline and version 1 of six models
- [x] Baselines for comparison
- [x] First run on 658 real open-licence texts: 42 candidate places
- [x] App, backend and admin panel working together on one database
- [x] First paper draft, with results left empty

## 7. Work remaining

- [ ] Collect real social media posts after approval
- [ ] Label them with two people and measure agreement
- [ ] Retrain and report real accuracy. Version 1 was trained mostly on generated data
- [ ] Check places in the field or with local guides
- [ ] Complete the paper (target: June 2027)

## 8. How we will measure success

| Question | Measure |
|---|---|
| Are place names found correctly? | F1 score, for each language type |
| Are hidden and known places separated? | Macro-F1 |
| Is the location close? | Error in metres; share within 1 km and 5 km |
| Does the credibility score help? | AUC and precision of the top 10 and 20 |
| Are the places real? | Share confirmed by a visit or guide |

## 9. Ethics

- Only public posts that are visible without login
- No names, usernames or photos stored; author IDs are hashed
- Short text snippets only, deleted on request
- Unsafe, private or sensitive places are not published

## 10. Novelty: what makes Unmapped different

| Others | Unmapped |
|---|---|
| Show places already on the map | Looks for places that are **missing from the map** |
| Mostly English or Chinese text | Built for **mixed Urdu, Roman Urdu and English** |
| Need a name or GPS position | Estimates location from phrases like **"20 min upar"** |
| Trust the source or the AI | **Credibility score plus human approval** |
| Let a language model write the plan | **Optimizer** with real limits and verified places |
| City travel times | Travel times **adjusted for mountain roads** |

**In one sentence:** Unmapped turns scattered local knowledge into verified places that a traveller can plan a trip around.

**We do not claim:**
- to be the first AI travel app in Pakistan
- that chat, bookings or location sharing are new ideas
- any accuracy before testing on real labelled data
