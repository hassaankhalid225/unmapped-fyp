"""Build real, openly licensed posts for the MVP regions (no scraping, no personal data).

    python pipelines/open_corpus.py --wikivoyage enwikivoyage-latest-pages-articles.xml.bz2 \\
        --urwiki ur.parquet --uci "Roman Urdu DataSet.csv" --out ml/data/raw/posts_open.jsonl

Sources (download the files first; links in ml/kaggle/KAGGLE_GUIDE.md):

| source | licence | script |
|---|---|---|
| English Wikivoyage dump (dumps.wikimedia.org) | CC BY-SA | english |
| Urdu Wikipedia (huggingface.co/datasets/wikimedia/wikipedia, 20231101.ur) | CC BY-SA | urdu |
| UCI "Roman Urdu Data Set" (doi:10.24432/C58325) | CC BY 4.0 | roman_urdu |

Encyclopaedia/guide text is not social media: the paper must report it as a separate
source. `author_hash` is the hashed article title (or a hashed row id for UCI), so the
split never puts two sentences of one article in train and test. Reading the parquet
needs `pyarrow`.
"""

from __future__ import annotations

import argparse
import bz2
import csv
import hashlib
import json
import random
import re
import xml.etree.ElementTree as ET
from collections.abc import Iterator
from pathlib import Path

from common import MAX_SNIPPET, hash_author

# Names that make a text about Swat / Malam Jabba or Murree / Galiyat (en, roman-ur, ur).
REGION_TERMS = {
    "swat-malam-jabba": [
        "swat", "malam jabba", "mingora", "saidu sharif", "kalam", "bahrain", "madyan", "miandam",
        "ushu", "usho", "utror", "gabral", "mahodand", "kundol", "izmis", "fizagat", "marghazar",
        "chuprial", "khwazakhela", "matta", "barikot", "udegram", "butkara", "shingardar", "mankial",
        "سوات", "مالم جبہ", "مینگورہ", "سیدو شریف", "کالام", "بحرین", "مدین", "میاندم", "اتروڑ",
        "مہوڈنڈ", "کنڈول", "فضاگٹ", "مرغزار",
    ],
    "murree-galiyat": [
        "murree", "galyat", "galiyat", "nathia gali", "nathiagali", "ayubia", "dunga gali",
        "changla gali", "khanspur", "bhurban", "patriata", "mushkpuri", "miranjani", "thandiani",
        "khaira gali", "ghora gali", "kuldana", "مری", "گلیات", "نتھیا گلی", "ایوبیہ", "ڈونگا گلی",
        "چنگلا گلی", "بھوربن", "پتریاٹہ", "مشکپوری", "میرانجانی", "ٹھنڈیانی",
    ],
}  # fmt: skip
# Also a country, a word ("kalam" = speech/poetry, "مری" = died) or a common place name:
# these count only next to an unambiguous name, or on a page about the region.
AMBIGUOUS = {"bahrain", "kalam", "matta", "madyan", "بحرین", "مدین", "مری", "usho"}
# Roman-Urdu comments are general-purpose; keep those about travel or the outdoors.
TRAVEL_TERMS = [
    "trip", "tour", "ghoom", "sair", "safar", "pahar", "pahaar", "barf", "barfbari", "jheel", "jhil",
    "abshar", "aabshar", "darya", "waadi", "wadi", "valley", "lake", "hotel", "northern", "hill",
    "mountain", "snow", "picnic", "view", "point", "chairlift", "jeep", "trek", "hike",
]  # fmt: skip

SENT_SPLIT = re.compile(r"(?<=[.!?۔؟])\s+")
_WORD_CACHE: dict[str, re.Pattern[str]] = {}


def _term_re(term: str) -> re.Pattern[str]:
    if term not in _WORD_CACHE:
        _WORD_CACHE[term] = re.compile(rf"(?<![\w؀-ۿ]){re.escape(term)}(?![\w؀-ۿ])", re.IGNORECASE)
    return _WORD_CACHE[term]


def region_of(text: str, *, page_region: str | None = None) -> str | None:
    """Region named in `text`. Ambiguous names only count when the page is already about
    that region or an unambiguous name of it appears too."""
    best, best_n = None, 0
    for r, terms in REGION_TERMS.items():
        found = [t for t in terms if _term_re(t).search(text)]
        strong = [t for t in found if t not in AMBIGUOUS]
        n = len(found) if strong or page_region == r else 0
        if n > best_n:
            best, best_n = r, n
    return best


def chunks(text: str, limit: int = MAX_SNIPPET) -> Iterator[str]:
    """Sentences packed into snippets of at most `limit` chars (Research/07: <= 280)."""
    buf = ""
    for sent in SENT_SPLIT.split(text):
        sent = sent.strip()
        if not sent:
            continue
        if len(sent) > limit:
            sent = sent[:limit].rsplit(" ", 1)[0]
        if buf and len(buf) + 1 + len(sent) > limit:
            yield buf
            buf = sent
        else:
            buf = f"{buf} {sent}".strip()
    if buf:
        yield buf


# --- wikitext -> plain text ---------------------------------------------------------
LISTING = re.compile(r"\{\{\s*(?:see|do|eat|drink|sleep|buy|listing|go)\s*\|(.*?)\}\}", re.I | re.S)
TEMPLATE = re.compile(r"\{\{[^{}]*\}\}")
LINK = re.compile(r"\[\[(?:[^|\]]*\|)?([^\]]*)\]\]")
EXT_LINK = re.compile(r"\[https?://\S+\s*([^\]]*)\]")
NOISE = re.compile(r"<ref[^>]*?/>|<ref.*?</ref>|<!--.*?-->|<[^>]+>|'{2,}|^[*#:;]+|^=+|=+$", re.S | re.M)


def _listing(m: re.Match[str]) -> str:
    parts = (p.partition("=") for p in m.group(1).split("|"))
    fields = {k.strip().lower(): v.strip() for k, _, v in parts}
    name, content = fields.get("name", ""), fields.get("content", "")
    return f"{name}: {content}" if name and content else name or content


def wikitext_to_text(wt: str) -> str:
    wt = LISTING.sub(_listing, wt)
    for _ in range(4):  # nested templates
        wt = TEMPLATE.sub("", wt)
    wt = re.sub(r"\[\[(?:File|Image|Category|[a-z]{2,3}):[^\]]*\]\]", "", wt, flags=re.I)
    wt = LINK.sub(r"\1", wt)
    wt = EXT_LINK.sub(r"\1", wt)
    wt = NOISE.sub("", wt)
    return re.sub(r"\s+", " ", wt).strip()


# Urdu Wikipedia: drop the reference / see-also / category tail and bare links
UR_TAIL = re.compile(r"\n\s*(?:حوالہ جات|حوالے|مزید دیکھیے|بیرونی روابط|مآخذ)\s*\n.*", re.S)
URL = re.compile(r"https?://\S+")


def clean_ur(text: str) -> str:
    return re.sub(r"\s+", " ", URL.sub(" ", UR_TAIL.sub("", text))).strip()


def _post(source: str, text: str, group: str, region: str, lang: str, licence: str) -> dict:
    return {
        "id": f"{source}-{hashlib.sha1(f'{group}|{text}'.encode()).hexdigest()[:12]}",
        "source": source,
        "text": text,
        "author_hash": hash_author(f"{source}:{group}"),
        "date": None,
        "geotag": None,
        "lang_hint": lang,
        "region": region,
        "licence": licence,
    }


def _pages(stream) -> Iterator[tuple[str, str]]:
    """(title, wikitext) of every article page in a MediaWiki XML dump."""
    for _, el in ET.iterparse(stream, events=("end",)):
        if el.tag.rsplit("}", 1)[-1] != "page":
            continue
        ns = el.tag[: el.tag.index("}") + 1] if "}" in el.tag else ""
        title = el.findtext(f"{ns}title") or ""
        wt = el.findtext(f"{ns}revision/{ns}text") or ""
        page_ns = el.findtext(f"{ns}ns")
        el.clear()
        if page_ns in (None, "0") and not wt.lower().startswith("#redirect"):
            yield title, wt


def from_wikivoyage(path: Path) -> list[dict]:
    out: list[dict] = []
    with bz2.open(path) as stream:
        pages = [*_pages(stream)]
    for title, wt in pages:
        if "pakistan" not in wt.lower() and "khyber" not in wt.lower():
            continue
        page_region = region_of(title)
        for c in chunks(wikitext_to_text(wt)):
            if region := region_of(c, page_region=page_region):
                out.append(_post("wikivoyage_en", c, title, region, "english", "CC BY-SA 4.0"))
    return out


def from_urwiki(path: Path) -> list[dict]:
    import pyarrow.parquet as pq

    out: list[dict] = []
    pf = pq.ParquetFile(path)
    for batch in pf.iter_batches(columns=["title", "text"], batch_size=2000):
        for title, text in zip(
            batch.column("title").to_pylist(), batch.column("text").to_pylist(), strict=True
        ):
            if (
                not region_of(title)
                and sum(
                    bool(_term_re(t).search(text))
                    for r in REGION_TERMS.values()
                    for t in r
                    if t not in AMBIGUOUS
                )
                < 3
            ):
                continue
            page_region = region_of(title)
            for c in chunks(clean_ur(text)):
                if region := region_of(c, page_region=page_region):
                    out.append(_post("wikipedia_ur", c, title, region, "urdu", "CC BY-SA 3.0"))
    return out


def from_uci(path: Path, max_negatives: int) -> list[dict]:
    """Region mentions are kept, plus a fixed random sample of other comments: real
    Roman-Urdu text that names no place (negatives for M1)."""
    raw = path.read_bytes()
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        text = raw.decode("latin-1")
    out, negatives = [], []
    for i, row in enumerate(csv.reader(text.splitlines())):
        if not row or not row[0].strip():
            continue
        comment = re.sub(r"\s+", " ", row[0]).strip()[:MAX_SNIPPET]
        region = region_of(comment)
        travel = any(_term_re(t).search(comment) for t in TRAVEL_TERMS)
        if region:
            out.append(_post("uci_roman_urdu", comment, str(i), region, "roman_urdu", "CC BY 4.0"))
        elif len(comment.split()) >= 4:
            negatives.append((not travel, i, comment))
    # travel-ish comments first (harder negatives), then a seeded random fill
    random.Random(42).shuffle(negatives)
    negatives.sort(key=lambda t: t[0])
    return out + [
        _post("uci_roman_urdu", c, str(i), "unknown", "roman_urdu", "CC BY 4.0")
        for _, i, c in negatives[:max_negatives]
    ]


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--wikivoyage", type=Path)
    ap.add_argument("--urwiki", type=Path)
    ap.add_argument("--uci", type=Path)
    ap.add_argument("--uci-negatives", type=int, default=300)
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args()
    rows: list[dict] = []
    if a.wikivoyage:
        rows += from_wikivoyage(a.wikivoyage)
    if a.urwiki:
        rows += from_urwiki(a.urwiki)
    if a.uci:
        rows += from_uci(a.uci, a.uci_negatives)
    seen, unique = set(), []
    for r in rows:
        if r["id"] not in seen:
            seen.add(r["id"])
            unique.append(r)
    a.out.parent.mkdir(parents=True, exist_ok=True)
    with a.out.open("w", encoding="utf-8") as f:
        f.writelines(json.dumps(r, ensure_ascii=False) + "\n" for r in unique)
    by = {}
    for r in unique:
        by[(r["source"], r["region"])] = by.get((r["source"], r["region"]), 0) + 1
    print(
        json.dumps(
            {"posts": len(unique), "by_source_region": {f"{s}/{g}": n for (s, g), n in sorted(by.items())}}
        )
    )


if __name__ == "__main__":
    main()
