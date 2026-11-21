"""Synthetic code-mixed travel-post generator (gold spans + M2 labels).

Why: real annotated data (D1, Documentation/06 §2) takes months. This generator gives
the exact same *annotated-post* format as the Label Studio converter, so every training
script, notebook and test runs end-to-end on day one. Rules:

* Synthetic numbers are NEVER reported in the paper. They are smoke tests and a
  pre-training warm-up (curriculum: synthetic -> weak -> gold).
* Hidden-spot entities are split into disjoint pools, so `entity_holdout` measures
  generalisation to unseen names rather than memorisation.

Annotated-post format (one JSON per line)::

    {"id", "text", "source", "author_hash", "date", "geotag", "region", "script",
     "label_source", "spans": [[start, end, label], ...],
     "mentions": [{"start", "end", "text", "cls", "worthy", "entity_id"}]}
"""

from __future__ import annotations

import argparse
import hashlib
import random
import re
from dataclasses import dataclass
from datetime import date, timedelta

from unmapped_ml.data import synthetic_lexicon as lex
from unmapped_ml.data.io import write_jsonl

_SLOT = re.compile(r"\{(\w)\}")


@dataclass(frozen=True, slots=True)
class Entity:
    entity_id: str
    region: str
    name: str
    name_ur: str
    lat: float
    lng: float
    cls: str  # hidden | known
    worthy: bool
    category: str


def build_entities(seed: int = 0) -> list[Entity]:
    rng = random.Random(seed)
    out: list[Entity] = []
    for region, prefixes in lex.HIDDEN_PREFIX.items():
        anchors = lex.ANCHORS[region]
        for pi, (pre, pre_ur) in enumerate(prefixes):
            # each prefix forms 2 spots with different head words
            for hi in rng.sample(range(len(lex.HEADS)), 2):
                variants, head_ur, cat = lex.HEADS[hi]
                a = anchors[rng.randrange(len(anchors))]
                out.append(
                    Entity(
                        entity_id=f"{region}:h{pi}:{hi}",
                        region=region,
                        name=f"{pre} {variants[0]}",
                        name_ur=f"{pre_ur} {head_ur}",
                        lat=round(a[2] + rng.uniform(-0.06, 0.06), 5),
                        lng=round(a[3] + rng.uniform(-0.06, 0.06), 5),
                        cls="hidden",
                        worthy=rng.random() < 0.9,
                        category=cat,
                    )
                )
        for ki, (name, name_ur, lat, lng, worthy) in enumerate(lex.KNOWN[region]):
            out.append(Entity(f"{region}:k{ki}", region, name, name_ur, lat, lng, "known", worthy, "known"))
    return out


def _variant(name: str, rng: random.Random) -> str:
    """Spelling noise: alternative head word ("Jheel" -> "Lake"/"Jhil"), casing."""
    for variants, _, _ in lex.HEADS:
        head = variants[0]
        if name.endswith(" " + head) and rng.random() < 0.4:
            name = name[: -len(head)] + rng.choice(variants)
            break
    r = rng.random()
    return name.lower() if r < 0.25 else name


def _hint(script: str, rng: random.Random) -> str:
    return rng.choice(lex.HINTS[script]).replace("{n}", str(rng.choice([1, 2, 3, 5, 10, 15, 20, 30, 45])))


class Generator:
    def __init__(self, seed: int = 0, n_authors: int = 400) -> None:
        self.rng = random.Random(seed)
        self.entities = build_entities(seed)
        self.authors = [
            hashlib.sha256(f"author-{seed}-{i}".encode()).hexdigest()[:16] for i in range(n_authors)
        ]

    def _fill(self, template: str, slots: dict[str, tuple[str, str | None]]) -> tuple[str, list[list]]:
        """Fill {X} slots; return text and spans for slots that carry a label."""
        text, spans, pos = "", [], 0
        for m in _SLOT.finditer(template):
            text += template[pos : m.start()]
            value, label = slots[m.group(1)]
            if label and value:
                spans.append([len(text), len(text) + len(value), label])
            text += value
            pos = m.end()
        return text + template[pos:], spans

    def post(self, i: int, entities: list[Entity]) -> dict:
        rng = self.rng
        script = rng.choices(["roman_urdu", "english", "urdu", "mixed"], weights=[45, 25, 18, 12])[0]
        region = rng.choice(list(lex.ANCHORS))
        anchor = rng.choice(lex.ANCHORS[region])
        a_name = anchor[1] if script == "urdu" or (script == "mixed" and rng.random() < 0.3) else anchor[0]
        emoji = rng.choice(lex.EMOJI)
        meta = {
            "id": f"syn-{i}",
            "source": rng.choice(lex.SOURCES),
            "author_hash": rng.choice(self.authors),
            "date": str(date(2024, 1, 1) + timedelta(days=rng.randrange(900))),
            "region": region,
            "script": script,
            "label_source": "synthetic",
        }
        pool = [e for e in entities if e.region == region]
        if rng.random() < 0.15 or not pool:  # negative / no-PLACE post
            tpl = rng.choice(lex.NEGATIVE_TEMPLATES[script]).replace("{n}", str(rng.randint(2, 6)))
            text, spans = self._fill(tpl, {"A": (a_name, "ANCHOR"), "E": (emoji, None)})
            mentions = [
                {"start": (k := text.lower().find(m)), "end": k + len(m), "text": text[k : k + len(m)],
                 "cls": "not_a_place", "worthy": False, "entity_id": None}
                for m in lex.METAPHOR_MENTIONS if m in text.lower()
            ]  # fmt: skip
            return {**meta, "text": text, "spans": spans, "mentions": mentions, "geotag": None}

        ent = rng.choice(pool)
        urdu_place = script == "urdu" or (script == "mixed" and rng.random() < 0.5)
        p_name = ent.name_ur if urdu_place else _variant(ent.name, rng)
        h_script = "urdu" if script == "urdu" else ("english" if script == "english" else "roman_urdu")
        hint = _hint(h_script, rng)
        tpl = rng.choice(lex.TEMPLATES[script])
        slots = {
            "A": (a_name, "ANCHOR"),
            "P": (p_name, "PLACE"),
            "H": (hint, "ROUTE_HINT"),
            "R": (lex.REGION_NAME[region][1 if script == "urdu" else 0], "ANCHOR"),
            "E": (emoji, None),
        }
        text, spans = self._fill(tpl, slots)
        if rng.random() < 0.2:
            text += " #" + rng.choice(["pakistan", "travel", "northernareas", region.split("-")[0]])
        mentions = [
            {
                "start": s,
                "end": e,
                "text": text[s:e],
                "cls": ent.cls,
                "worthy": ent.worthy,
                "entity_id": ent.entity_id,
            }
            for s, e, lab in spans
            if lab == "PLACE"
        ]
        geotag = None
        if rng.random() < 0.3:
            geotag = [round(ent.lat + rng.gauss(0, 0.004), 5), round(ent.lng + rng.gauss(0, 0.004), 5)]
        return {**meta, "text": text, "spans": spans, "mentions": mentions, "geotag": geotag}

    def corpus(self, n: int, holdout_frac: float = 0.2) -> list[dict]:
        """`holdout_frac` of hidden entities only appear in rows flagged `entity_holdout=True`."""
        hidden = [e for e in self.entities if e.cls == "hidden"]
        self.rng.shuffle(hidden)
        n_hold = int(len(hidden) * holdout_frac)
        held = {e.entity_id for e in hidden[:n_hold]}
        seen = [e for e in self.entities if e.entity_id not in held]
        unseen = [e for e in self.entities if e.entity_id in held or e.cls == "known"]
        rows = []
        for i in range(n):
            is_hold = self.rng.random() < holdout_frac
            row = self.post(i, unseen if is_hold else seen)
            row["entity_holdout"] = is_hold and any(m["entity_id"] in held for m in row["mentions"])
            rows.append(row)
        return rows


def gazetteer_rows(seed: int = 0, known_coverage: float = 0.8) -> list[dict]:
    """Gazetteer for the synthetic world: anchors + most (not all) known attractions.

    OSM never covers every known attraction, so ~20 % are left out to keep
    `osm_match_score` an informative-but-imperfect feature.
    """
    rng = random.Random(seed)
    rows = [
        {"name": n, "lat": la, "lng": lo, "kind": "town", "aliases": ur}
        for region in lex.ANCHORS
        for n, ur, la, lo in lex.ANCHORS[region]
    ]
    for e in build_entities(seed):
        if e.cls == "known" and rng.random() < known_coverage:
            rows.append(
                {"name": e.name, "lat": e.lat, "lng": e.lng, "kind": "attraction", "aliases": e.name_ur}
            )
    return rows


def main() -> None:
    import csv

    from unmapped_ml.paths import PROCESSED

    ap = argparse.ArgumentParser(description="Generate the synthetic annotated corpus")
    ap.add_argument("--n", type=int, default=6000)
    ap.add_argument("--seed", type=int, default=13)
    ap.add_argument("--out", default=str(PROCESSED / "synthetic_annotated.jsonl"))
    ap.add_argument("--gazetteer-out", default=str(PROCESSED / "synthetic_gazetteer.csv"))
    a = ap.parse_args()
    n = write_jsonl(Generator(a.seed).corpus(a.n), a.out)
    with open(a.gazetteer_out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["name", "lat", "lng", "kind", "aliases"])
        w.writeheader()
        w.writerows(gazetteer_rows(a.seed))
    print(f"wrote {n} synthetic annotated posts -> {a.out}")


if __name__ == "__main__":
    main()
