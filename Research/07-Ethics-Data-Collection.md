# Ethics & Data Collection Rules

## Allowed
- **Public, logged-out** posts and comments (Instagram/Facebook public pages and groups visible without login), YouTube titles/descriptions via the **official YouTube Data API**, public travel blogs.
- Store a **text snippet ≤ 280 characters**, date, coarse geotag (if public), source type, and **HMAC-hashed author handle** (`pipelines/common.py`).
- In-app submissions and check-ins from consenting users.

## Not allowed
- Logging in to scrape, bypassing rate limits or paywalls, or using private groups.
- Storing images, full posts, raw usernames, profile data or follower graphs.
- Profiling individuals. Data is used only to discover places.
- Publishing a spot without human verification.

## Why
- Platform terms: Instagram's Graph API allows only 30 unique hashtags per 7 days. TikTok's Research API is limited to academic researchers in the US, EEA, UK, Switzerland, Canada and Brazil, so University of Sargodha is not eligible.
- The US *Meta v. Bright Data* (2024) ruling concerned logged-out public data only. It is not Pakistani law, so we stay conservative.
- PECA 2016 §16 consent principles. Draft PDP Bill principles (minimisation, purpose limitation, deletion).

## Process
1. Supervisor/department sign-off on this document before collection starts (S2).
2. Takedown: delete any snippet on request within 7 days.
3. The released dataset contains hashed IDs only, under a research-only licence.
