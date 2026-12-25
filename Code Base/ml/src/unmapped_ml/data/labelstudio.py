"""Label Studio <-> annotated-post conversion (config: annotation/label_studio_ner.xml).

* `export_to_annotated(tasks)`  LS JSON export -> annotated posts (one per annotator
  per task; `annotator` field set) for training and agreement.
* `to_ls_tasks(posts, gaz)`     raw posts -> LS import tasks with weak-label
  *predictions*, so annotators correct instead of starting from zero.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from unmapped_ml.geocode.gazetteer import Gazetteer
from unmapped_ml.ner.weak_labeler import weak_spans

SPAN_FROM = "ner"


def _annotation_to_post(task: dict[str, Any], ann: dict[str, Any]) -> dict[str, Any]:
    data = task.get("data", {})
    text: str = data["text"]
    regions: dict[str, dict[str, Any]] = {}
    script = data.get("lang_hint")
    for r in ann.get("result", []):
        v = r.get("value", {})
        if r.get("from_name") == "script":
            script = (v.get("choices") or [script])[0]
            continue
        reg = regions.setdefault(r.get("id", f"{v.get('start')}-{v.get('end')}"), {})
        if r.get("from_name") == SPAN_FROM:
            reg.update(start=v["start"], end=v["end"], label=v["labels"][0])
        elif r.get("from_name") == "hidden":
            reg["cls"] = v["choices"][0]
        elif r.get("from_name") == "worthy":
            reg["worthy"] = v["choices"][0] == "tourist_worthy"
    spans = sorted([[g["start"], g["end"], g["label"]] for g in regions.values() if "label" in g])
    mentions = [
        {
            "start": g["start"],
            "end": g["end"],
            "text": text[g["start"] : g["end"]],
            "cls": g.get("cls", "hidden"),
            "worthy": g.get("worthy", True),
            "entity_id": None,
        }
        for g in regions.values()
        if g.get("label") == "PLACE" or g.get("cls") == "not_a_place"
    ]
    return {
        "id": str(data.get("id", task.get("id"))),
        "text": text,
        "source": data.get("source", "unknown"),
        "author_hash": data.get("author_hash", ""),
        "date": data.get("date"),
        "geotag": data.get("geotag"),
        "region": data.get("region", "unknown"),
        "script": script or "unknown",
        "label_source": "gold",
        "annotator": str(ann.get("completed_by", "?")),
        "spans": spans,
        "mentions": sorted(mentions, key=lambda m: m["start"]),
    }


def export_to_annotated(tasks: list[dict[str, Any]], *, all_annotators: bool = False) -> list[dict[str, Any]]:
    """By default keep one annotation per task: the latest non-cancelled one (the adjudicated version)."""
    out: list[dict[str, Any]] = []
    for t in tasks:
        anns = [a for a in t.get("annotations", []) if not a.get("was_cancelled")]
        if not anns:
            continue
        if all_annotators:
            out.extend(_annotation_to_post(t, a) for a in anns)
        else:
            latest = max(anns, key=lambda a: a.get("updated_at") or a.get("created_at") or "")
            out.append(_annotation_to_post(t, latest))
    return out


def unanswered_places(tasks: list[dict[str, Any]]) -> list[str]:
    """Ids of tasks whose exported annotation has a PLACE without a hidden/known/not_a_place
    or worthy answer. The converter fills defaults, which must never become gold labels."""
    bad = []
    for t in tasks:
        anns = [a for a in t.get("annotations", []) if not a.get("was_cancelled")]
        if not anns:
            continue
        ann = max(anns, key=lambda a: a.get("updated_at") or a.get("created_at") or "")
        res = ann.get("result", [])
        places = {
            r.get("id")
            for r in res
            if r.get("from_name") == SPAN_FROM and "PLACE" in r.get("value", {}).get("labels", [])
        }
        answered = [
            {r.get("id") for r in res if r.get("from_name") == q and r.get("value", {}).get("choices")}
            for q in ("hidden", "worthy")
        ]
        if places - (answered[0] & answered[1]):
            bad.append(str(t.get("data", {}).get("id", t.get("id"))))
    return bad


def to_ls_tasks(posts: list[dict[str, Any]], gaz: Gazetteer, model_version: str = "weak-lf-v1") -> list[dict]:
    tasks = []
    for p in posts:
        result = [
            {
                "id": f"w{i}",
                "from_name": SPAN_FROM,
                "to_name": "text",
                "type": "labels",
                "value": {"start": s, "end": e, "text": p["text"][s:e], "labels": [lab]},
            }
            for i, (s, e, lab) in enumerate(weak_spans(p["text"], gaz))
        ]
        tasks.append({"data": p, "predictions": [{"model_version": model_version, "result": result}]})
    return tasks


def main() -> None:
    from unmapped_ml.data.io import write_jsonl

    ap = argparse.ArgumentParser(description="Label Studio conversion")
    sub = ap.add_subparsers(dest="cmd", required=True)
    e = sub.add_parser("export", help="LS export JSON -> annotated jsonl")
    e.add_argument("--ls-json", required=True)
    e.add_argument("--out", required=True)
    e.add_argument("--all-annotators", action="store_true")
    i = sub.add_parser("preannotate", help="raw posts jsonl -> LS tasks JSON with weak predictions")
    i.add_argument("--posts", required=True)
    i.add_argument("--gazetteer", required=True)
    i.add_argument("--out", required=True)
    a = ap.parse_args()
    if a.cmd == "export":
        tasks = json.loads(Path(a.ls_json).read_text(encoding="utf-8"))
        if not a.all_annotators and (bad := unanswered_places(tasks)):
            raise SystemExit(
                f"{len(bad)} tasks have a PLACE without a hidden/worthy answer; fix them in Label Studio "
                f"and export again: {', '.join(bad[:20])}"
            )
        n = write_jsonl(export_to_annotated(tasks, all_annotators=a.all_annotators), a.out)
        print(f"wrote {n} annotated posts -> {a.out}")
    else:
        posts = [
            json.loads(line)
            for line in Path(a.posts).read_text(encoding="utf-8").splitlines()
            if line.strip()
        ]
        tasks = to_ls_tasks(posts, Gazetteer.from_csv(a.gazetteer))
        Path(a.out).write_text(json.dumps(tasks, ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"wrote {len(tasks)} Label Studio tasks -> {a.out}")


if __name__ == "__main__":
    main()
