"""Typed records flowing through the discovery pipeline."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(slots=True)
class Post:
    id: str
    source: str
    text: str
    author_hash: str
    date: str | None = None
    geotag: tuple[float, float] | None = None
    lang_hint: str | None = None


@dataclass(slots=True)
class Mention:
    post_id: str
    text: str
    label: str  # PLACE | ANCHOR | ROUTE_HINT
    start: int
    end: int
    score: float = 1.0


@dataclass(slots=True)
class Candidate:
    name: str
    lat: float | None
    lng: float | None
    uncertainty_m: int
    post_ids: list[str] = field(default_factory=list)
    authors: set[str] = field(default_factory=set)
    sources: set[str] = field(default_factory=set)
    geotags: list[tuple[float, float]] = field(default_factory=list)
    snippets: list[str] = field(default_factory=list)
    hidden_prob: float = 0.5
    credibility: float | None = None
    route_hints: list[str] = field(default_factory=list)
