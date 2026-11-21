"""Weak supervision for M1: labelling functions (LFs) that emit char spans.

Used to (1) pre-annotate posts for Label Studio so humans only correct, and
(2) create a weakly-labelled training set. The paper reports results with and
without these labels (Research/05 §5.3). LFs follow Research/05 §1:

* ANCHOR      settlement/area names from the gazetteer (towns, villages, regions)
* PLACE       known attractions from the gazetteer + "<name> <head-word>" patterns
* ROUTE_HINT  distance / time / direction / mode clues (en, roman-ur, ur)

Conflicts are resolved by LF priority, then span length. No overlapping spans.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from unmapped_ml.geocode.gazetteer import Gazetteer
from unmapped_ml.ner.bio import Span, example_from_spans
from unmapped_ml.text.normalize import promo_score

_UR = "؀-ۿ"
_NUM = r"(?:\d+(?:\.\d+)?|ek|do|teen|char|paanch|aik|one|two|three|half|aadha)"
_UNIT = r"(?:mins?|minutes?|minute|hrs?|hours?|ghant[ae]y?|km|kms|kilometers?|meters?|m)"
_MODE = r"(?:ka|ki|ke)?\s*(?:trek|hike|walk|drive|paidal|raasta|rasta|safar|jeep ride)"
_DIR = r"(?:upar|oopar|aage|agay|peeche|pichay|neeche|niche|andar|uphill|downhill|away|ahead|from the road|from road|from (?:the )?main road)"

ROUTE_PATTERNS: tuple[re.Pattern[str], ...] = tuple(
    re.compile(p, re.IGNORECASE)
    for p in (
        rf"\b(?:around |about |approx\.? |takriban |lagbhag )?{_NUM}\s*{_UNIT}\b(?:\s+{_MODE}\b)?(?:\s+{_DIR}\b)?",
        rf"\b(?:chairlift|lift|road|sarak|bridge|pul|masjid|school|bazaar|bazar|hotel|camp|river|darya)\s+(?:ke|ka|ki|k)\s+{_DIR}\b",
        r"\b(?:jeep track|jeep road|kacha raasta|kachi sarak|kacha rasta|off[- ]road track|steep climb|trekking trail)\b",
        rf"\b(?:{_DIR})\s+(?:wala|wali|walay)\s+(?:raasta|rasta|track)\b",
        # Urdu script
        rf"(?<![{_UR}])(?:کے|سے)\s+(?:اوپر|آگے|پیچھے|نیچے|قریب|پاس)(?![{_UR}])",
        r"\d+\s*(?:منٹ|گھنٹے|گھنٹہ|کلومیٹر)(?:\s+(?:پیدل|کی مسافت|اوپر|آگے))?",
        rf"(?<![{_UR}])(?:جیپ ٹریک|کچا راستہ|پیدل راستہ)(?![{_UR}])",
    )
)

_HEAD_EN = (
    r"point|top|lake|jheel|jhil|aabshar|abshar|waterfall|falls|meadows?|valley|peak|ridge|"
    r"view ?point|banda|sar|glacier|spring|chashma|forest|pass|maidan|dhok|kas|nala"
)
_HEAD_UR = r"پوائنٹ|جھیل|آبشار|ٹاپ|میدان|چشمہ|گلیشیئر|وادی|چوٹی|بانڈہ|سر"
_PLACE_EN = re.compile(rf"\b((?:[A-Za-z][A-Za-z'-]+ ){{1,2}}(?:{_HEAD_EN}))\b", re.IGNORECASE)
_PLACE_UR = re.compile(rf"((?:[{_UR}]+ ){{1,2}}(?:{_HEAD_UR}))(?![{_UR}])")

# words that may precede a head noun but are not part of the name
_STOP = {
    "the", "a", "an", "is", "to", "from", "at", "near", "visit", "visited", "went", "go", "se", "ke",
    "ka", "ki", "k", "main", "mein", "upar", "neeche", "peeche", "gaye", "gae", "wala", "wali", "aur",
    "best", "beautiful", "amazing", "this", "that", "our", "my", "and", "of", "in", "on", "kya", "hai",
    "tha", "ye", "yeh", "wo", "woh", "bohat", "bahut", "khoobsurat", "pyari", "sundar", "ek", "aik",
    "famous", "hidden", "secret", "local", "small", "chota", "choti", "bara", "bari", "next", "last",
    "کے", "سے", "کا", "کی", "میں", "اور", "یہ", "وہ", "ایک", "خوبصورت", "اوپر", "آگے", "پیچھے", "نیچے",
    "قریب", "پاس", "ہم", "پر",
}  # fmt: skip
_METAPHORS = {"heaven", "jannat", "paradise", "جنت"}
_GENERIC = {"view point", "viewpoint", "top", "lake", "waterfall", "point", "valley"}

PRIORITY = {"gazetteer": 3, "route": 2, "head": 1}


@dataclass(frozen=True, slots=True)
class WeakSpan:
    start: int
    end: int
    label: str
    lf: str


def _trim(text: str, start: int, end: int) -> tuple[int, int] | None:
    """Drop stop-words at the left edge of a candidate name."""
    words = text[start:end].split(" ")
    while words and words[0].lower().strip(".,!?") in _STOP:
        start += len(words[0]) + 1
        words = words[1:]
    if len(words) < 2 and words and words[0].lower() in _GENERIC:
        return None
    if not words or any(w.lower() in _METAPHORS for w in words):
        return None
    return start, end


def lf_gazetteer(text: str, gaz: Gazetteer) -> list[WeakSpan]:
    return [
        WeakSpan(s, e, "ANCHOR" if entry.is_settlement else "PLACE", "gazetteer")
        for s, e, entry in gaz.occurrences(text)
    ]


def lf_route(text: str) -> list[WeakSpan]:
    return [
        WeakSpan(m.start(), m.end(), "ROUTE_HINT", "route") for p in ROUTE_PATTERNS for m in p.finditer(text)
    ]


def lf_head_noun(text: str) -> list[WeakSpan]:
    if promo_score(text) >= 0.5:  # promotional posts: no PLACE (Research/05 §4 ex. 2)
        return []
    out: list[WeakSpan] = []
    for rx in (_PLACE_EN, _PLACE_UR):
        for m in rx.finditer(text):
            if (trimmed := _trim(text, m.start(1), m.end(1))) is not None:
                out.append(WeakSpan(*trimmed, "PLACE", "head"))
    return out


def resolve_conflicts(spans: list[WeakSpan]) -> list[Span]:
    chosen: list[WeakSpan] = []
    for s in sorted(spans, key=lambda s: (-PRIORITY[s.lf], -(s.end - s.start), s.start)):
        if all(s.end <= c.start or s.start >= c.end for c in chosen):
            chosen.append(s)
    return sorted(((c.start, c.end, c.label) for c in chosen), key=lambda x: x[0])


def weak_spans(text: str, gaz: Gazetteer) -> list[Span]:
    return resolve_conflicts([*lf_gazetteer(text, gaz), *lf_route(text), *lf_head_noun(text)])


def weak_example(post: dict, gaz: Gazetteer) -> dict:
    """A raw post row (pipelines/ format) → weakly-labelled NER row."""
    from unmapped_ml.data.scripts import detect_script

    text = post["text"]
    return example_from_spans(
        text,
        weak_spans(text, gaz),
        id=post["id"],
        author_hash=post.get("author_hash", ""),
        script=post.get("lang_hint") or detect_script(text),
        region=post.get("region", "unknown"),
        label_source="weak",
    )
