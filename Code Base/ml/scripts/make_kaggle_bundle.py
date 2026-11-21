"""Pack everything Kaggle needs into one zip -> upload it as a Kaggle Dataset.

    cd "Code Base/ml"
    python scripts/make_kaggle_bundle.py              # -> dist/unmapped-ml-bundle.zip

Contents: pyproject.toml, src/, configs/, kaggle/, data/gazetteer_seed.csv,
data/samples/, data/processed/ (if built) and data/raw/ only with --include-raw
(raw posts are personal data: Research/07 — keep the Kaggle dataset PRIVATE).
"""

from __future__ import annotations

import argparse
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INCLUDE = [
    "pyproject.toml",
    "README.md",
    "src",
    "configs",
    "kaggle",
    "data/gazetteer_seed.csv",
    "data/samples",
    "data/processed",
]
SKIP_PARTS = {"__pycache__", ".ipynb_checkpoints", ".pytest_cache", ".ruff_cache"}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(ROOT / "dist" / "unmapped-ml-bundle.zip"))
    ap.add_argument(
        "--include-raw", action="store_true", help="also pack data/raw (keep the dataset private!)"
    )
    a = ap.parse_args()
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    items = INCLUDE + (["data/raw"] if a.include_raw else [])
    n = 0
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for item in items:
            p = ROOT / item
            if not p.exists():
                print(f"skip (missing): {item}")
                continue
            files = [p] if p.is_file() else [f for f in p.rglob("*") if f.is_file()]
            for f in files:
                if SKIP_PARTS & set(f.relative_to(ROOT).parts):
                    continue
                z.write(f, Path("ml") / f.relative_to(ROOT))
                n += 1
    print(f"wrote {n} files -> {out} ({out.stat().st_size / 2**20:.1f} MB)")
    print("Upload it at https://www.kaggle.com/datasets -> New Dataset (keep it Private).")


if __name__ == "__main__":
    main()
