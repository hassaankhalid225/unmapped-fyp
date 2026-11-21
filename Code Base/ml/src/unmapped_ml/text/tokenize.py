"""Word tokenisation that keeps character offsets.

The NER pipeline works on *words* (BIO tags per word) and must map predictions back
to character spans of the original post, so every token carries (start, end).
Urdu script, Latin letters/digits and single punctuation/emoji are separate tokens.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

# Arabic-script block + Arabic presentation forms; \w covers Latin letters/digits.
_TOKEN_RE = re.compile(r"[\w؀-ۿݐ-ݿﭐ-﷿ﹰ-﻿]+|[^\w\s]", re.UNICODE)


@dataclass(frozen=True, slots=True)
class Token:
    text: str
    start: int
    end: int


def tokenize(text: str) -> list[Token]:
    return [Token(m.group(0), m.start(), m.end()) for m in _TOKEN_RE.finditer(text)]


def words(text: str) -> list[str]:
    return [t.text for t in tokenize(text)]
