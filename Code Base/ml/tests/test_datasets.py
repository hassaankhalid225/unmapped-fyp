"""Data layer: tokenisation, BIO, weak labels, synthetic corpus, Label Studio, splits, build."""

import json

from unmapped_ml.data.agreement import agreement
from unmapped_ml.data.build import build, weak_annotate
from unmapped_ml.data.labelstudio import export_to_annotated, to_ls_tasks, unanswered_places
from unmapped_ml.data.scripts import detect_script
from unmapped_ml.data.splits import assign_splits, region_holdout
from unmapped_ml.data.synthetic import Generator
from unmapped_ml.geocode.gazetteer import GazEntry, Gazetteer
from unmapped_ml.ner.bio import repair, spans_to_tags, tag_spans, tags_to_char_spans
from unmapped_ml.ner.weak_labeler import weak_spans
from unmapped_ml.text.tokenize import tokenize

GAZ = Gazetteer(
    [
        GazEntry("Malam Jabba", 34.7997, 72.5717, "town", ("مالم جبہ",)),
        GazEntry("Mingora", 34.7795, 72.3625, "town"),
        GazEntry("Chuprial", 34.87, 72.46, "village"),
        GazEntry("Pindi Point", 33.91, 73.38, "viewpoint"),
    ]
)


def _labelled(text: str) -> list[tuple[str, str]]:
    return [(text[s:e], lab) for s, e, lab in weak_spans(text, GAZ)]


def test_tokenize_keeps_offsets_for_mixed_script():
    text = "Malam Jabba se 20 min, زیرو پوائنٹ!"
    for t in tokenize(text):
        assert text[t.start : t.end] == t.text
    assert [t.text for t in tokenize("زیرو پوائنٹ")] == ["زیرو", "پوائنٹ"]


def test_bio_roundtrip_and_repair():
    text = "Malam Jabba se 20 min upar Zero Point gaye"
    spans = [(0, 11, "ANCHOR"), (15, 26, "ROUTE_HINT"), (27, 37, "PLACE")]
    toks = tokenize(text)
    tags = spans_to_tags(toks, spans)
    assert tags == [
        "B-ANCHOR",
        "I-ANCHOR",
        "O",
        "B-ROUTE_HINT",
        "I-ROUTE_HINT",
        "I-ROUTE_HINT",
        "B-PLACE",
        "I-PLACE",
        "O",
    ]
    assert tags_to_char_spans(text, toks, tags) == spans
    assert repair(["O", "I-PLACE", "I-PLACE", "I-ANCHOR"]) == ["O", "B-PLACE", "I-PLACE", "B-ANCHOR"]
    assert tag_spans(["B-PLACE", "I-PLACE", "O", "B-ANCHOR"]) == [(0, 2, "PLACE"), (3, 4, "ANCHOR")]


def test_weak_labels_follow_annotation_guideline_examples():
    # Research/05 §4 example 1
    assert _labelled("Malam Jabba se 20 min upar Zero Point gaye, kya view tha") == [
        ("Malam Jabba", "ANCHOR"),
        ("20 min upar", "ROUTE_HINT"),
        ("Zero Point", "PLACE"),
    ]
    # example 2: promotional -> no PLACE, only the anchor
    assert _labelled("Best hotel in Mingora, book now 50% off DM for rates") == [("Mingora", "ANCHOR")]
    # example 3: Urdu script
    out = _labelled("مالم جبہ کے اوپر زیرو پوائنٹ سے پورا سوات نظر آتا ہے")
    assert (
        ("مالم جبہ", "ANCHOR") in out and ("کے اوپر", "ROUTE_HINT") in out and ("زیرو پوائنٹ", "PLACE") in out
    )
    # known attraction in the gazetteer is a PLACE, not an ANCHOR
    assert ("Pindi Point", "PLACE") in _labelled("Sunset at Pindi Point was crazy")
    assert ("1 hour trek from the road", "ROUTE_HINT") in _labelled(
        "Jarogo waterfall near Chuprial, 1 hour trek from the road"
    )


def test_detect_script():
    assert detect_script("مالم جبہ کے اوپر زیرو پوائنٹ") == "urdu"
    assert detect_script("Malam Jabba se 20 min upar gaye, kya view tha") == "roman_urdu"
    assert detect_script("Hiked to the waterfall near the road") == "english"
    assert detect_script("Malam Jabba se upar زیرو پوائنٹ gaye") == "mixed"


def test_synthetic_spans_are_exact_and_entity_holdout_is_disjoint():
    rows = Generator(seed=3).corpus(400)
    for r in rows:
        for s, e, lab in r["spans"]:
            assert 0 <= s < e <= len(r["text"]) and lab in {"PLACE", "ANCHOR", "ROUTE_HINT"}
        for m in r["mentions"]:
            assert r["text"][m["start"] : m["end"]] == m["text"]
    held = {
        m["entity_id"] for r in rows if r["entity_holdout"] for m in r["mentions"] if m["cls"] == "hidden"
    }
    seen = {
        m["entity_id"] for r in rows if not r["entity_holdout"] for m in r["mentions"] if m["cls"] == "hidden"
    }
    assert held and not (held & seen)


def test_labelstudio_roundtrip_and_agreement():
    text = "Malam Jabba se 20 min upar Zero Point gaye"

    def ann(who, place_end):
        return {
            "completed_by": who,
            "result": [
                {
                    "id": "a",
                    "from_name": "ner",
                    "type": "labels",
                    "value": {"start": 0, "end": 11, "labels": ["ANCHOR"]},
                },
                {
                    "id": "p",
                    "from_name": "ner",
                    "type": "labels",
                    "value": {"start": 27, "end": place_end, "labels": ["PLACE"]},
                },
                {"id": "p", "from_name": "hidden", "type": "choices", "value": {"choices": ["hidden"]}},
                {
                    "id": "p",
                    "from_name": "worthy",
                    "type": "choices",
                    "value": {"choices": ["tourist_worthy"]},
                },
            ],
        }

    tasks = [
        {
            "id": 1,
            "data": {"id": "t1", "text": text, "author_hash": "x"},
            "annotations": [ann(1, 37), ann(2, 31)],
        }
    ]
    posts = export_to_annotated(tasks, all_annotators=True)
    assert len(posts) == 2 and posts[0]["mentions"][0] == {
        "start": 27, "end": 37, "text": "Zero Point", "cls": "hidden", "worthy": True, "entity_id": None,
    }  # fmt: skip
    agr = agreement(posts)["1~2"]
    assert agr["tasks"] == 1 and 0 < agr["token_kappa"] < 1 and agr["span_f1_exact"] == 0.5
    ls = to_ls_tasks([{"id": "x", "text": text}], GAZ)
    labels = [r["value"]["labels"][0] for r in ls[0]["predictions"][0]["result"]]
    assert labels == ["ANCHOR", "ROUTE_HINT", "PLACE"]


def test_splits_group_by_author_and_stay_frozen(tmp_path):
    rows = [
        {"id": f"p{i}", "author_hash": f"a{i % 30}", "script": ["urdu", "english"][i % 2]} for i in range(300)
    ]
    manifest = tmp_path / "m.json"
    split = assign_splits(rows, manifest=manifest)
    by_author: dict[str, set] = {}
    for r in rows:
        by_author.setdefault(r["author_hash"], set()).add(split[r["id"]])
    assert all(len(s) == 1 for s in by_author.values())
    assert {"train", "dev", "test"} <= set(split.values())
    again = assign_splits([*rows, {"id": "new", "author_hash": "zz", "script": "urdu"}], manifest=manifest)
    assert all(again[k] == v for k, v in split.items())
    assert region_holdout([{"id": "a", "region": "x"}, {"id": "b", "region": "y"}], "x") == {
        "a": "test",
        "b": "train",
    }


def test_build_keeps_weak_and_synthetic_out_of_gold_test(tmp_path):
    gold = Generator(seed=1).corpus(120)
    for p in gold:
        p["label_source"] = "gold"
        p["id"] = "g" + p["id"]
    weak = weak_annotate(
        [{"id": "w1", "text": "Malam Jabba se 20 min upar Zero Point", "author_hash": "w"}], GAZ
    )
    stats = build(gold=gold, weak=weak, synthetic=Generator(seed=2).corpus(50), gaz=GAZ, out_dir=tmp_path)
    assert stats["has_gold"]
    for split in ("dev", "test"):
        assert set(stats["ner"][split]["by_source"]) == {"gold"}
    assert {"weak", "synthetic", "gold"} <= set(stats["ner"]["train"]["by_source"])
    m2 = [json.loads(line) for line in (tmp_path / "m2_train.jsonl").read_text(encoding="utf-8").splitlines()]
    assert m2 and len(m2[0]["tabular"]) == 9 and "[" in m2[0]["context"]


def test_unanswered_place_is_reported_before_it_becomes_gold():
    label = {"id": "r", "from_name": "ner", "value": {"start": 0, "end": 10, "labels": ["PLACE"]}}
    hidden = {"id": "r", "from_name": "hidden", "value": {"choices": ["known"]}}
    worthy = {"id": "r", "from_name": "worthy", "value": {"choices": ["tourist_worthy"]}}

    def task(tid: str, result: list) -> dict:
        return {"data": {"id": tid, "text": "Zero Point"}, "annotations": [{"result": result}]}

    tasks = [task("ok", [label, hidden, worthy]), task("bad", [label, worthy]), task("empty", [])]
    assert unanswered_places(tasks) == ["bad"]
