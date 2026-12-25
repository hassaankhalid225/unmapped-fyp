"""Split raw posts into ready-to-import Label Studio files for two annotators (Research/05).

    cd "Code Base/ml"
    python scripts/make_annotation_kit.py --posts data/raw/posts_open.jsonl

Writes dist/annotation-kit.zip: a 50-post pilot and a 20 % overlap set (both annotators
label them), one set per annotator, the labelling form and the guides. The posts are not
committed (data/ and dist/ are git-ignored).
"""

from __future__ import annotations

import argparse
import json
import random
import zipfile
from collections import defaultdict
from pathlib import Path

from unmapped_ml.data.labelstudio import to_ls_tasks
from unmapped_ml.geocode.gazetteer import Gazetteer

ROOT = Path(__file__).resolve().parents[1]
RESEARCH = ROOT.parents[1] / "Research"


def split(posts: list[dict], *, pilot: int, overlap: float, seed: int) -> dict[str, list[dict]]:
    """Every set keeps the same mix of sources."""
    rng = random.Random(seed)
    by_source: dict[str, list[dict]] = defaultdict(list)
    for p in posts:
        by_source[p["source"]].append(p)
    order = []  # interleave the sources in proportion to their size
    for rows in by_source.values():
        rng.shuffle(rows)
        order += [((i + rng.random()) / len(rows), p) for i, p in enumerate(rows)]
    mixed = [p for _, p in sorted(order, key=lambda x: x[0])]
    rest = mixed[pilot:]
    n = round(len(rest) * overlap)
    single = rest[n:]
    return {
        "1_pilot_both": mixed[:pilot],
        "2_overlap_both": rest[:n],
        "3_annotator_A": single[::2],
        "4_annotator_B": single[1::2],
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--posts", required=True)
    ap.add_argument("--gazetteer", default=str(ROOT / "data" / "gazetteer.csv"))
    ap.add_argument("--out", default=str(ROOT / "dist" / "annotation-kit.zip"))
    ap.add_argument("--pilot", type=int, default=50)
    ap.add_argument("--overlap", type=float, default=0.2)
    ap.add_argument("--seed", type=int, default=42)
    a = ap.parse_args()
    posts = [json.loads(x) for x in Path(a.posts).read_text(encoding="utf-8").splitlines() if x.strip()]
    gaz = Gazetteer.from_csv(a.gazetteer)
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(a.out, "w", zipfile.ZIP_DEFLATED) as z:
        for name, rows in split(posts, pilot=a.pilot, overlap=a.overlap, seed=a.seed).items():
            z.writestr(f"{name}.json", json.dumps(to_ls_tasks(rows, gaz), ensure_ascii=False, indent=1))
            print(f"{name}: {len(rows)} posts")
        z.write(ROOT / "annotation" / "label_studio_ner.xml", "label_studio_ner.xml")
        z.write(ROOT / "annotation" / "HOW_TO_LABEL.md", "HOW_TO_LABEL.md")
        z.write(RESEARCH / "05-Dataset-Annotation-Guidelines.md", "Annotation-Guidelines.md")
    print(f"wrote {a.out}")


if __name__ == "__main__":
    main()
