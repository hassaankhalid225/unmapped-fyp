"""Filesystem locations. Every path the ML package uses is defined here.

`ROOT` is the `Code Base/ml` checkout (configs, data, artifacts). On Kaggle/Colab set
`UNMAPPED_ML_ROOT` to a writable working copy (e.g. /kaggle/working/ml) and the
same code runs unchanged. `RESOURCES` ships inside the wheel so the API image can
import the text normaliser without the repo checkout.
"""

import os
from pathlib import Path

PACKAGE = Path(__file__).resolve().parent
ROOT = Path(os.environ.get("UNMAPPED_ML_ROOT", PACKAGE.parents[1]))  # Code Base/ml
RESOURCES = PACKAGE / "resources"
CONFIGS = Path(os.environ.get("UNMAPPED_ML_CONFIGS", ROOT / "configs"))
DATA = ROOT / "data"
PROCESSED = DATA / "processed"
ARTIFACTS = Path(os.environ.get("UNMAPPED_ML_ARTIFACTS", ROOT / "artifacts"))
REPORTS = ROOT / "reports"


def artifact_path(configured: str) -> Path:
    """Config values look like "artifacts/m1_ner"; resolve them under ARTIFACTS so the
    UNMAPPED_ML_ARTIFACTS override (Kaggle, tests) is honoured. Absolute paths pass through."""
    p = Path(configured)
    if p.is_absolute():
        return p
    parts = p.parts
    return ARTIFACTS.joinpath(*parts[1:]) if parts and parts[0] == "artifacts" else ROOT / p
