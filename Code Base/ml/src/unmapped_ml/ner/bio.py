"""BIO helpers: char spans <-> word tags, repair and span extraction.

A *span* is ``(start_char, end_char, label)``. Labels are ``PLACE | ANCHOR | ROUTE_HINT``.
"""

from __future__ import annotations

from collections.abc import Iterable, Sequence

from unmapped_ml.text.tokenize import Token, tokenize

ENTITY_TYPES: tuple[str, ...] = ("PLACE", "ANCHOR", "ROUTE_HINT")
LABELS: tuple[str, ...] = ("O", *(f"{p}-{t}" for t in ENTITY_TYPES for p in ("B", "I")))

Span = tuple[int, int, str]


def spans_to_tags(tokens: Sequence[Token], spans: Iterable[Span]) -> list[str]:
    """Tag every word overlapping a span. Earlier (sorted by start, longest first) spans win."""
    tags = ["O"] * len(tokens)
    for start, end, label in sorted(spans, key=lambda s: (s[0], -(s[1] - s[0]))):
        idx = [i for i, t in enumerate(tokens) if t.start < end and t.end > start]
        if not idx or any(tags[i] != "O" for i in idx):
            continue
        tags[idx[0]] = f"B-{label}"
        for i in idx[1:]:
            tags[i] = f"I-{label}"
    return tags


def repair(tags: Sequence[str]) -> list[str]:
    """Turn an orphan ``I-X`` (no preceding B-X/I-X) into ``B-X`` — common model output glitch."""
    out: list[str] = []
    prev = "O"
    for tag in tags:
        if tag.startswith("I-") and prev[2:] != tag[2:]:
            tag = "B-" + tag[2:]
        out.append(tag)
        prev = tag
    return out


def tag_spans(tags: Sequence[str]) -> list[tuple[int, int, str]]:
    """Word-index spans ``(first_word, last_word_exclusive, label)`` from (repaired) BIO tags."""
    out: list[tuple[int, int, str]] = []
    start, label = None, None
    for i, tag in enumerate([*repair(tags), "O"]):
        if tag.startswith("I-") and label == tag[2:]:
            continue
        if label is not None and start is not None:
            out.append((start, i, label))
            start, label = None, None
        if tag.startswith("B-"):
            start, label = i, tag[2:]
    return out


def tags_to_char_spans(text: str, tokens: Sequence[Token], tags: Sequence[str]) -> list[Span]:
    return [(tokens[a].start, tokens[b - 1].end, lab) for a, b, lab in tag_spans(tags)]


def example_from_spans(text: str, spans: Iterable[Span], **meta: object) -> dict:
    """One training row: words, tags and the metadata used for splitting/breakdowns."""
    toks = tokenize(text)
    return {"text": text, "tokens": [t.text for t in toks], "tags": spans_to_tags(toks, spans), **meta}
