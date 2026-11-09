"""Text normalisation for code-mixed Urdu / Roman-Urdu / English posts."""

from __future__ import annotations

import re
import unicodedata
from functools import lru_cache

from unmapped_ml.paths import RESOURCES

URL_RE = re.compile(r"https?://\S+|www\.\S+")
HANDLE_RE = re.compile(r"@\w+")
HASHTAG_RE = re.compile(r"#(\w+)")
WS_RE = re.compile(r"\s+")
REPEAT_RE = re.compile(r"(.)\1{2,}")  # "boohhht" → "boohht"
TOKEN_RE = re.compile(r"[\w؀-ۿ]+|[^\w\s]", re.UNICODE)
ARABIC_RE = re.compile(r"[؀-ۿ]")


@lru_cache
def roman_variants() -> dict[str, str]:
    out: dict[str, str] = {}
    for line in (RESOURCES / "roman_urdu_variants.tsv").read_text(encoding="utf-8").splitlines():
        if not line or line.startswith("#"):
            continue
        variant, canonical = line.split("\t")[:2]
        out[variant.strip()] = canonical.strip()
    return out


def script_of(token: str) -> str:
    if ARABIC_RE.search(token):
        return "urdu"
    if token.isascii() and any(c.isalpha() for c in token):
        return "latin"
    return "other"


def normalize(text: str, *, keep_case: bool = False) -> str:
    """NFKC, strip URLs/handles, split hashtags, squash repeats, canonicalise Roman-Urdu spellings."""
    t = unicodedata.normalize("NFKC", text)
    t = URL_RE.sub(" ", t)
    t = HANDLE_RE.sub(" ", t)
    t = HASHTAG_RE.sub(lambda m: " " + re.sub(r"(?<=[a-z])(?=[A-Z])", " ", m.group(1)) + " ", t)
    t = REPEAT_RE.sub(r"\1\1", t)
    variants = roman_variants()
    tokens = []
    for tok in TOKEN_RE.findall(t):
        low = tok.lower()
        if script_of(tok) == "latin" and low in variants:
            tokens.append(variants[low])
        else:
            tokens.append(tok if keep_case else low if script_of(tok) == "latin" else tok)
    return WS_RE.sub(" ", " ".join(tokens)).strip()


def shingles(text: str, k: int = 5) -> set[str]:
    t = normalize(text)
    return {t[i : i + k] for i in range(max(1, len(t) - k + 1))}


def jaccard(a: set[str], b: set[str]) -> float:
    return len(a & b) / len(a | b) if a and b else 0.0


def dedupe(texts: list[str], threshold: float = 0.8) -> list[int]:
    """Indices of texts to keep (first occurrence wins). O(n²) — fine for ≤ 20k posts; use MinHash LSH beyond."""
    keep: list[int] = []
    sigs: list[set[str]] = []
    for i, t in enumerate(texts):
        s = shingles(t)
        if all(jaccard(s, o) < threshold for o in sigs):
            keep.append(i)
            sigs.append(s)
    return keep


PROMO_WORDS = {
    "book",
    "booking",
    "dm",
    "discount",
    "off",
    "offer",
    "rates",
    "price",
    "whatsapp",
    "call",
    "deal",
}


def promo_score(text: str) -> float:
    """0..1 share of promotional cue words — a credibility feature (M3)."""
    toks = normalize(text).split()
    if not toks:
        return 0.0
    hits = sum(1 for t in toks if t in PROMO_WORDS) + text.count("%")
    return min(1.0, hits / 4)
