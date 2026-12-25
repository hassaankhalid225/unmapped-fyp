# Discovering and Verifying Hidden Tourist Spots from Code-Mixed Urdu/Roman-Urdu Social Media in Data-Scarce Mountain Regions

> **Draft v0.1, 2026-12-25.** Sections 1, 2, 4 and 5 are written. Every result is a blank marked
> **[TBD]**, because no human-labelled data exists yet. Never fill a blank with a score from
> synthetic or machine-labelled data. **[CITE]** marks a reference to find and read. Statements about
> related work come from `02-Literature-Review.md`; check each one against the original paper.

**Authors:** [names, affiliations]

## Abstract
Many places that travellers value in the mountains of northern Pakistan are missing from digital
maps. Knowledge of them circulates in informal social media posts that mix Urdu, Roman Urdu and
English and refer to places by unofficial names and rough directions. We present a pipeline that
finds such places in text, separates hidden spots from known ones, estimates where they are, and
ranks them for human verification. We build a corpus of **[TBD]** posts about Swat and Galiyat,
annotated by two annotators (Cohen's κ = **[TBD]**). On held-out posts, a fine-tuned XLM-R tagger
reaches an entity F1 of **[TBD]** against **[TBD]** for a rule-based baseline, and the hidden-spot
classifier reaches a macro-F1 of **[TBD]** against **[TBD]** for TF-IDF. Field checks confirm
**[TBD]**% of the top-ranked candidates as real and reachable. We release the annotated corpus with
hashed authors under a research-only licence.

## 1. Introduction
Digital maps and travel guides cover the well-known attractions of Swat and Galiyat, but not all the
places that local people know. One example is a viewpoint that locals near Malam Jabba call "Zero
Point". A traveller may read about it in a post such as "Malam Jabba se 20 min upar Zero Point gaye"
("we went to Zero Point, 20 minutes above Malam Jabba"), but cannot find it by searching a map.

Finding such places automatically is hard for four reasons. First, the text is **code-mixed**: one
post may combine Urdu script, Roman Urdu and English, and Roman Urdu has no standard spelling.
Second, the names are **informal**, and may be ordinary phrases ("upar wala view point"). Third, the
location is given **relative to a known place**, as a travel time or direction rather than
coordinates. Fourth, posts may be promotional, outdated or wrong, and sending travellers to an
unsafe or non-existent place in the mountains has real consequences.

Existing work covers parts of this problem. Studies that discover points of interest mostly use
English or Chinese text and depend on geotags. Urdu named-entity datasets do not target tourism. Work
on travel planning assumes that the set of places is already known. We address the step before
planning: which places exist, where they are, and whether they can be trusted.

Our contributions are:
1. **A corpus** of **[TBD]** short travel texts about Swat and Galiyat in Urdu, Roman Urdu, English
   and mixed script, annotated with places, anchors and route hints, and with the class of each place.
2. **Two models**: a tagger for place mentions, and a classifier that combines text with map and
   evidence features to separate hidden spots, known places and non-places.
3. **A resolver for informal places** that combines geotags, anchors and route hints and reports its
   uncertainty.
4. **A credibility model** with monotonic constraints that orders candidates for human moderators.
5. **An end-to-end evaluation** in which people check the surfaced places in the field.

## 2. Related work
**Travel planning.** Trip design is commonly modelled as an orienteering problem with time windows,
for which iterated local search gives good solutions quickly (Vansteenwegen et al., 2009). Language
models alone satisfy few constraints: on TravelPlanner, GPT-4-Turbo agents reach a final pass rate of
0.6% (Xie et al., 2024). Combining a language model with a formal solver raises this sharply (Hao et
al., 2025). ITINERA (Tang et al., 2024) and TripCraft (2025) study urban, data-rich settings. We take
from this work that planning belongs to a solver, and study the missing input: the places themselves.

**Discovering points of interest.** Earlier work clusters geotagged photos and posts to find
attractions **[CITE]**. This needs many geotagged posts per place, which hidden spots do not have.

**Urdu and Roman Urdu.** Urdu named-entity datasets exist **[CITE: MK-PUCIT, UNER]**, as does recent
work on Roman Urdu **[CITE]**. Multilingual encoders such as XLM-R (Conneau et al., 2020) and MuRIL
(Khanuja et al., 2021) cover Urdu script; spelling variation in Roman Urdu remains a problem. We
found no tourism-focused dataset for this language mix.

**Locating places from text.** Toponym resolution links names to gazetteer entries **[CITE]**. Informal
places have no entry, so the location must be inferred from the surrounding description.

## 3. Dataset
> Method written; all numbers wait for the real corpus.

**Sources and ethics.** We collect only public text that is visible without logging in, YouTube
titles and descriptions through the official API, and public travel blogs. We keep a snippet of at
most 280 characters, the date, a coarse public geotag and a keyed hash of the author handle. We store
no images, usernames or profile data, and delete a snippet on request within seven days. The plan was
approved by **[TBD: who, when]**.

**Openly licensed text.** We add 658 snippets from English Wikivoyage (157), Urdu Wikipedia (197)
and the UCI Roman Urdu Data Set (304). They are reported separately because they are not travel posts.

**Annotation.** Annotators mark three span types: PLACE (a specific visitable spot, named or
informal), ANCHOR (a well-known place used as a reference) and ROUTE_HINT (a distance, time, direction
or mode of travel). Each PLACE is labelled hidden, known or not a place, and worth visiting or not. A
place is *known* if it appears on Google Maps or OpenStreetMap within 5 km of its anchor. Rules
pre-label the text and the annotators correct it. Two annotators share 20% of the posts, and the lead
resolves disagreements.

| | Urdu | Roman Urdu | English | Mixed | Total |
|---|---|---|---|---|---|
| Posts | [TBD] | [TBD] | [TBD] | [TBD] | [TBD] |
| PLACE spans | [TBD] | [TBD] | [TBD] | [TBD] | [TBD] |
| Token-level κ | [TBD] | [TBD] | [TBD] | [TBD] | [TBD] |

**Splits.** Posts are split 70/10/20 into training, development and test sets, stratified by script
and grouped by author, so no author appears in two sets. The test set is frozen. Machine-labelled and
synthetic text is used for training only.

## 4. Method
The pipeline has six steps: normalise and remove duplicates, tag mentions, classify them, estimate
locations, merge mentions of the same spot, and score credibility. Its output is a queue for human
moderators. No place reaches users without human approval.

**4.1 Normalisation.** We apply Unicode NFKC, remove links and handles, split hashtags, shorten
repeated letters and map frequent Roman Urdu spelling variants to one form. Posts whose character
5-gram Jaccard similarity is 0.8 or more are treated as duplicates.

**4.2 Mention tagging (M1).** We fine-tune XLM-R base with a linear layer over the first sub-word of
each word and a linear-chain CRF. Transitions that break the BIO scheme are forbidden, so every
output is a valid sequence. Each training sentence is weighted by its label source: 1.0 for human,
0.5 for synthetic and 0.3 for machine labels. We use layer-wise learning-rate decay and stop early on
development F1.

**4.3 Hidden-spot classification (M2).** The encoder reads the mention together with up to 64 tokens
of context on each side. Its representation is joined with nine features, passed through a small
network: the match score against OpenStreetMap names, a Google match flag, the number of mentions and
of distinct authors, the presence of a route hint, the distance to the nearest settlement, and scores
for promotional, exclusivity and commercial wording. Mentions are counted across scripts by
transliterating Urdu and comparing consonant skeletons, so "زیرو پوائنٹ" and "Zero Point" count as
one spot. One output predicts the three classes and a second predicts whether the place is worth
visiting.

**4.4 Locating informal places.** The resolver tries three sources in order: (i) a gazetteer match,
which means the place is already known; (ii) the median of the posts' geotags, with a radius of 750 m
for several geotags and 1.5 km for one; and (iii) the position of an anchor in the same post. For an
anchor, a route hint sets the radius: stated distances are used directly, and times are converted
with a fixed speed for walking, jeep or car (60, 250 and 500 m per minute). Without a hint the radius
is 5 km. The result is always a point with an uncertainty radius, never an exact claim.

**4.5 Merging.** Mentions are merged when their normalised names have a token-set similarity of at
least 85 and their estimated positions are within 3 km, or when either position is unknown.

**4.6 Credibility (M3).** A gradient-boosted tree model (LightGBM) scores each candidate from ten
features, including mentions, distinct authors, source diversity, geotag agreement, promotional
wording and check-ins. Monotonic constraints encode what we know in advance: more independent authors
can never lower the score, and more promotional wording can never raise it. The model orders the
moderation queue; it does not approve places.

## 5. Experimental setup
| ID | Question | Systems | Metric |
|---|---|---|---|
| E1 | How well are place mentions found? | rules, BiLSTM-CRF, mBERT, MuRIL, XLM-R, zero-shot and 5-shot LLM | entity P/R/F1, per script |
| E2 | Do machine pre-labels help? | XLM-R with and without them | F1 |
| E3 | Are hidden and known spots separated? | TF-IDF, XLM-R text only, XLM-R with features | macro-F1 |
| E4 | How accurate are the locations? | gazetteer, + geotags, + anchors and hints | median error, accuracy within 1 and 5 km |
| E5 | Does credibility order the queue well? | rule score, LightGBM | AUC, precision@10 and @20, ECE |
| E6 | Are the surfaced places real? | full pipeline | % real and reachable, % not on Google Maps or OSM |

We report the mean and standard deviation over three seeds and test differences with a paired
bootstrap. The BiLSTM-CRF has a character CNN and is trained from scratch with the same data, label
weights and CRF as M1. The language model receives the annotation rules in its prompt and returns
phrases with labels; phrases that do not occur in the post are discarded. We also train on Swat and test on Galiyat to measure transfer to a new region.

## 6. Results
> Do not write this section before the gold test set exists.

| System | P | R | F1 | F1 Urdu | F1 Roman Urdu | F1 mixed |
|---|---|---|---|---|---|---|
| Rules | [TBD] | [TBD] | [TBD] | [TBD] | [TBD] | [TBD] |
| BiLSTM-CRF | [TBD] | [TBD] | [TBD] | [TBD] | [TBD] | [TBD] |
| LLM, zero-shot | [TBD] | [TBD] | [TBD] | [TBD] | [TBD] | [TBD] |
| LLM, 5-shot | [TBD] | [TBD] | [TBD] | [TBD] | [TBD] | [TBD] |
| mBERT | [TBD] | [TBD] | [TBD] | [TBD] | [TBD] | [TBD] |
| MuRIL | [TBD] | [TBD] | [TBD] | [TBD] | [TBD] | [TBD] |
| XLM-R + CRF | [TBD] | [TBD] | [TBD] | [TBD] | [TBD] | [TBD] |

| System | macro-F1 | F1 hidden | F1 known | F1 not a place |
|---|---|---|---|---|
| TF-IDF + logistic regression | [TBD] | [TBD] | [TBD] | [TBD] |
| XLM-R, text only | [TBD] | [TBD] | [TBD] | [TBD] |
| XLM-R + features | [TBD] | [TBD] | [TBD] | [TBD] |

**Location (E4), credibility (E5), field validation (E6):** [TBD]

**Error analysis:** [TBD: 50 random errors per model, grouped by cause]. Two causes to look for, seen
while testing the pipeline: ordinary phrases that end in a place word ("entry point"), and a landmark
that is only visible from the anchor being placed next to it.

## 7. Limitations and ethics
**Coverage.** We study two regions, and public posts over-represent places that visitors with phones
and connectivity reach. **Location.** An anchor gives a search area, not a position, and a place that
is merely mentioned near an anchor can be located wrongly. **Definition of hidden.** Absence from a
map can also mean that a place is unsafe, private or sensitive. Publishing it may cause crowding or
harm, so moderators check safety, access and season, and can reject a real place. **Language.** The
spelling rules do not cover every Roman Urdu variant, and we do not cover Pashto. **Privacy.** We
study places, not people: no profile is built and the released data contains hashed identifiers only.

## 8. Conclusion
[TBD after the results.]

## Still needed
| Item | Depends on |
|---|---|
| Section 3 numbers, κ | supervisor approval, collection, two annotators |
| E1, E2, E3 | gold test set; choice of the LLM (all baselines are built) |
| E4, E6 | GPS positions and field checks |
| E5 | moderated and field-verified candidates |
| [CITE] entries | reading, then `references.bib` |
