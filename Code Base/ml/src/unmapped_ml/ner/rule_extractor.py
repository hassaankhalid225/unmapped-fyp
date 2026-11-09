"""Rule-based mention extractor — bootstraps weak labels and serves as the paper's non-ML baseline.

Real extraction uses the fine-tuned M1 model (ner/train.py → ner/infer.py).
"""

from __future__ import annotations

import re

from unmapped_ml.data.schemas import Mention, Post
from unmapped_ml.geocode.gazetteer import Gazetteer

# Place-type head words (en / roman-ur / ur) that usually end a place name.
HEADS = r"(?:point|top|lake|jheel|aabshar|waterfall|meadow|valley|peak|ridge|view ?point|banda|sar|گلی|جھیل|آبشار|پوائنٹ)"
PLACE_RE = re.compile(rf"\b((?:[A-Za-z][a-z]+ ){{0,2}}{HEADS})\b|([؀-ۿ]+ {HEADS})", re.IGNORECASE)
STOP_PREFIX = {
    "the",
    "a",
    "is",
    "to",
    "from",
    "at",
    "near",
    "visit",
    "went",
    "se",
    "ke",
    "ka",
    "ki",
    "main",
    "upar",
    "neeche",
    "peeche",
    "gaye",
    "gae",
    "wala",
    "wali",
    "aur",
    "best",
}


def extract(post: Post, gazetteer: Gazetteer) -> list[Mention]:
    out: list[Mention] = []
    for m in PLACE_RE.finditer(post.text):
        span = m.group(0).strip()
        words = span.split()
        while words and words[0].lower() in STOP_PREFIX:
            words = words[1:]
        if not words:
            continue
        name = " ".join(words)
        start = post.text.find(name, m.start())
        out.append(Mention(post.id, name, "PLACE", start, start + len(name), 0.6))
    for entry, score in gazetteer.find_in_text(post.text):
        i = post.text.lower().find(entry.name.lower())
        out.append(Mention(post.id, entry.name, "ANCHOR", max(i, 0), max(i, 0) + len(entry.name), score))
    return out
